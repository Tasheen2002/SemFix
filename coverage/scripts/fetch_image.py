"""Download a public GHCR image over connections that stall, then load it into Docker.

`docker pull` waits on a connection that has dropped to a few KB/s (seen 2026-12-11). Here each layer is fetched with
curl, which gives up on a slow connection and resumes where it stopped. Every file is checked against its SHA-256.
Layers are cached in the temp folder, so images that share layers download them once; clear() empties the cache.
"""
import hashlib, io, json, os, shutil, subprocess, tarfile, tempfile, time
from concurrent.futures import ThreadPoolExecutor

CACHE = os.path.join(tempfile.gettempdir(), "bump_image_blobs")
KINDS = "application/vnd.docker.distribution.manifest.v2+json, application/vnd.oci.image.manifest.v1+json, " \
        "application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json"


def curl(*x, timeout=120, follow=True):
    return subprocess.run(["curl", "-sSL" if follow else "-sS", *x], capture_output=True, timeout=timeout).stdout


def token(repo):
    return json.loads(curl("-m", "30", f"https://ghcr.io/token?scope=repository:{repo}:pull"))["token"]


def manifest(repo, ref):
    for k in range(5):
        raw = curl("-m", "30", "-H", f"Authorization: Bearer {token(repo)}", "-H", f"Accept: {KINDS}", f"https://ghcr.io/v2/{repo}/manifests/{ref}")
        try:
            m = json.loads(raw)
            if "errors" in m: raise ValueError(str(m["errors"])[:200])
            break
        except ValueError:
            if k == 4: raise
            time.sleep(5)
    if "manifests" in m:
        real = [x for x in m["manifests"] if x.get("platform", {}).get("os") == "linux"]
        pick = next((x for x in real if x["platform"].get("architecture") == "amd64"), real[0])
        return manifest(repo, pick["digest"])
    return raw, m


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


HOST, SERVERS = "pkg-containers.githubusercontent.com", [f"185.199.{n}.154" for n in (108, 109, 110, 111)]   # its public DNS addresses
BLOBS = {}                                                  # image -> its layer files, so they can be removed later
CHUNK = 32 << 20


def blob(repo, digest, size, deadline):
    """Fetch one layer in 32 MB pieces, each on a fresh connection: long connections slow to a few KB/s, new ones are fast."""
    name = digest.split(":")[1]; final = os.path.join(CACHE, name); part = final + ".part"
    if os.path.exists(final) and os.path.getsize(final) == size: return
    if not os.path.exists(part) or os.path.getsize(part) > size: open(part, "wb").close()
    url, born, empty, k = "", 0, 0, 0
    while True:
        have = os.path.getsize(part)
        if have == size:
            if sha(part) != name:
                os.remove(part); raise RuntimeError(f"checksum mismatch in layer {name[:12]}")
            os.replace(part, final); return
        if time.time() > deadline: raise TimeoutError(f"layer {name[:12]}: {have} of {size} bytes")
        try:
            if time.time() - born > 120:                     # the signed address expires after a few minutes
                url = curl("-m", "30", "-o", os.devnull, "-w", "%{redirect_url}", "-H", f"Authorization: Bearer {token(repo)}", f"https://ghcr.io/v2/{repo}/blobs/{digest}",
                           timeout=60, follow=False).decode()
                born = time.time()
                if not url.startswith(f"https://{HOST}/"): raise ValueError("no download address: " + url[:80])
            end = min(size, have + CHUNK) - 1; k += 1
            data = curl("-f", "--connect-timeout", "5", "-m", "60", "--speed-limit", "100000", "--speed-time", "3", "--resolve", f"{HOST}:443:{SERVERS[k % 4]}", "-r", f"{have}-{end}", url, timeout=90, follow=False)
            if len(data) > end - have + 1: raise ValueError("server ignored the range")
            if data:
                with open(part, "ab") as f: f.write(data)    # a piece that was cut off still counts
                empty = 0
            else:
                empty += 1                                   # some requests freeze: try the next server at once
                if empty % 4 == 0: born = 0; time.sleep(min(30, empty))
        except (subprocess.TimeoutExpired, ValueError, KeyError) as exc:
            print(f"  layer {name[:12]} at {have >> 20} MB: {exc!r:.150}", flush=True); born = 0; time.sleep(3)


def fetch(image, hours=2):
    """True when the image is loaded into Docker."""
    repo, tag = image.removeprefix("ghcr.io/").rsplit(":", 1)
    os.makedirs(CACHE, exist_ok=True)
    raw, m = manifest(repo, tag)
    blobs = {x["digest"]: x["size"] for x in [m["config"], *m["layers"]]}
    BLOBS[image] = {d.split(":")[1] for d in blobs}
    deadline = time.time() + hours * 3600
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda x: blob(repo, x[0], x[1], deadline), blobs.items()))
    mname = hashlib.sha256(raw).hexdigest()
    index = dict(schemaVersion=2, manifests=[dict(mediaType=m.get("mediaType", "application/vnd.oci.image.manifest.v1+json"), digest="sha256:" + mname, size=len(raw),
                                                  annotations={"io.containerd.image.name": image, "org.opencontainers.image.ref.name": tag})])
    proc = subprocess.Popen(["docker", "load"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        with tarfile.open(fileobj=proc.stdin, mode="w|") as t:
            for name, data in (("oci-layout", b'{"imageLayoutVersion":"1.0.0"}'), ("index.json", json.dumps(index).encode()), ("blobs/sha256/" + mname, raw)):
                i = tarfile.TarInfo(name); i.size = len(data); t.addfile(i, io.BytesIO(data))
            for d in blobs: t.add(os.path.join(CACHE, d.split(":")[1]), "blobs/sha256/" + d.split(":")[1])
        proc.stdin.close()
    except (BrokenPipeError, OSError):
        pass
    out = proc.stdout.read().decode(errors="replace"); proc.wait()
    if subprocess.run(["docker", "image", "inspect", image], capture_output=True).returncode == 0: return True
    print("docker load failed:", out[-300:], flush=True); return False


def forget(images, keep=()):
    """Delete the cached layers of these images, except layers that the images in keep still need."""
    need = set().union(*(BLOBS.get(i, set()) for i in keep))
    for i in images:
        for b in BLOBS.pop(i, set()) - need:
            for x in (b, b + ".part"):
                try: os.remove(os.path.join(CACHE, x))
                except OSError: pass


def clear():
    shutil.rmtree(CACHE, ignore_errors=True)


if __name__ == "__main__":
    import sys
    t = time.time(); print(fetch(sys.argv[1]), round(time.time() - t), "s")
