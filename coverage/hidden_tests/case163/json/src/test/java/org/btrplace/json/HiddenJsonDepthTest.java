package org.btrplace.json;

import java.io.StringReader;
import org.testng.annotations.Test;

/**
 * HIDDEN TEST (research deep check, Cases 163 and 168; never shown to a repair tool).
 *
 * json-smart 2.4.9 rejects deeply nested JSON ("Malicious payload, having non natural depths"); the fix moves to
 * json-smart 2.4.10. The project's tests only use the nesting depth of their own instance files. This DIFFERENTIAL
 * test reads nested JSON of increasing depth through the PRODUCTION entry point JSON.readInstance and prints, per
 * depth, whether the JSON parser accepted it (a later "not an instance" error is fine) or rejected it.
 * It asserts nothing; the runner compares the output of PRE (old json-smart) with BREAKING and FIXED.
 */
public class HiddenJsonDepthTest {

    private static final int[] DEPTHS = {50, 200, 399, 400, 401, 500, 1000, 2000};

    private static String nested(int depth) {
        StringBuilder b = new StringBuilder("{\"a\":");
        for (int i = 0; i < depth; i++) b.append('[');
        b.append('1');
        for (int i = 0; i < depth; i++) b.append(']');
        return b.append('}').toString();
    }

    private static final int[] WIDTHS = {100, 399, 401, 1000, 5000, 50000};

    /** Shallow JSON with many sibling elements. */
    private static String wide(int width, String element) {
        StringBuilder b = new StringBuilder("{\"a\":[");
        for (int i = 0; i < width; i++) b.append(i == 0 ? "" : ",").append(element);
        return b.append("]}").toString();
    }

    @Test
    public void printParserAcceptanceByWidth() {
        int id = 0;
        for (String element : new String[]{"[]", "[1]", "{}", "{\"b\":[1]}"}) {
            for (int width : WIDTHS) {
                System.out.println("HIDDEN_OUT|" + (id++) + "|" + width + " x " + element + ": " + read(wide(width, element)) + "|");
            }
        }
    }

    /** Information only (HIDDEN_INFO is not compared): pure nesting, which real instances do not reach. */
    @Test
    public void printParserAcceptanceByDepth() {
        for (int d : DEPTHS) {
            System.out.println("HIDDEN_INFO|depth " + d + ": " + read(nested(d)) + "|");
        }
    }

    private static String read(String json) {
            String outcome;
            try {
                JSON.readInstance(new StringReader(json));
                outcome = "PARSED";
            } catch (IllegalArgumentException e) {
                Throwable root = e;
                while (root.getCause() != null) root = root.getCause();
                boolean rejectedByParser = root.getClass().getName().startsWith("net.minidev");
                outcome = rejectedByParser ? "REJECTED_BY_PARSER" : "PARSED";
            } catch (StackOverflowError e) {
                outcome = "STACK_OVERFLOW";
            }
            return outcome;
    }
}
