package com.github.sparqlanything.engine.test;

import com.github.sparqlanything.engine.functions.RemoveTags;
import org.apache.jena.sparql.expr.NodeValue;
import org.junit.Test;

/**
 * HIDDEN TEST (coverage deep check, Case 181; never shown to a repair tool).
 *
 * fx:String.removeTags (RemoveTags) calls Jsoup.clean, which the jsoup update (1.14.2 -> 1.15.3) may change. The
 * project has no test of this function. This is a DIFFERENTIAL test: it prints the function's output for typical
 * inputs (one HIDDEN_OUT line each) and asserts nothing; the runner compares the PRE output (old jsoup) with the
 * BREAKING and FIXED output (new jsoup). Same output = the function is not affected by the update.
 */
public class HiddenRemoveTagsTest {

	private static final String[] INPUTS = {
			"<p>This is a test</p>",
			"<p>Hello</p>\n<p>World</p>",
			"  <b>a</b>  <i>b</i>  ",
			"line one<br>line two",
			"<div>\n  <span>x</span>\n</div>",
			"Tom &amp; Jerry's \"quote\" <tag>",
			"caf\u00e9 \u2013 na\u00efve &nbsp;x",
			"a < b and c > d",
			"<script>alert(1)</script>text",
			"<ul><li>one</li><li>two</li></ul>",
	};

	private static String esc(String s) {
		return s.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t");
	}

	@Test
	public void printRemoveTagsOutput() {
		RemoveTags f = new RemoveTags();
		for (int i = 0; i < INPUTS.length; i++) {
			String out = f.exec(NodeValue.makeString(INPUTS[i])).asString();
			System.out.println("HIDDEN_OUT|" + i + "|" + esc(out) + "|");
		}
	}
}
