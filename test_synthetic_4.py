"""Synthetic tests that verify string constants are properly escaped
when autoescape is enabled.  These cover the core invariant that ALL
expression output inside {{ }} must be escaped in autoescape mode,
regardless of whether the expression is a constant or a variable.
"""
import jinja2
from jinja2 import Environment
from markupsafe import Markup


class TestAutoescapeConstantEscaping:
    """When autoescape is enabled, constant string expressions containing
    HTML special characters must be escaped in the rendered output, just
    like variable expressions are.
    """

    def test_constant_string_escaped_in_autoescape_block(self):
        """A string literal inside {{ }} within an autoescape block
        must be HTML-escaped."""
        env = Environment()
        tmpl = env.from_string(
            '{% autoescape true %}{{ "<b>bold</b>" }}{% endautoescape %}'
        )
        result = tmpl.render()
        assert "&lt;" in result
        assert "&gt;" in result
        assert result == "&lt;b&gt;bold&lt;/b&gt;"

    def test_constant_string_escaped_with_env_autoescape(self):
        """A string literal inside {{ }} with environment-level
        autoescape=True must be HTML-escaped."""
        env = Environment(autoescape=True)
        tmpl = env.from_string('{{ "<div>content</div>" }}')
        result = tmpl.render()
        assert "<div>" not in result
        assert "&lt;div&gt;content&lt;/div&gt;" == result

    def test_scoped_autoescape_on_off(self):
        """Constant strings must be escaped inside autoescape=true
        sections but not outside them."""
        env = Environment(autoescape=True)
        tmpl = env.from_string(
            '{{ "<X>" }}'
            '{% autoescape false %}{{ "<X>" }}{% endautoescape %}'
            '{{ "<X>" }}'
        )
        parts = tmpl.render().split("<X>")
        # The middle one (autoescape false) is raw; the first and last
        # must be escaped.
        result = tmpl.render()
        assert result.count("&lt;X&gt;") == 2
        assert "<X>" in result  # the autoescape-false section

    def test_constant_with_special_chars_autoescape(self):
        """Multiple HTML special characters in a constant must all be
        escaped under autoescape."""
        env = Environment(autoescape=True)
        tmpl = env.from_string('{{ "<script>alert(\'xss\')</script>" }}')
        result = tmpl.render()
        assert "<script>" not in result
        assert "&lt;script&gt;" in result

    def test_compiled_source_contains_escaped_constant(self):
        """When compiling with autoescape=True, the generated Python
        source should contain the escaped form of string constants."""
        env = Environment(autoescape=True)
        source = env.compile_expression  # noqa: just checking compile works
        # Use the compile method to get raw source
        raw = env.compile('{{ "<hello>" }}', raw=True)
        assert "&lt;hello&gt;" in raw

    def test_constant_vs_variable_escaping_consistency(self):
        """A constant string and a variable with the same value must
        produce identical escaped output under autoescape."""
        env = Environment(autoescape=True)
        const_tmpl = env.from_string('{{ "<em>hi</em>" }}')
        var_tmpl = env.from_string('{{ x }}')
        const_result = const_tmpl.render()
        var_result = var_tmpl.render(x="<em>hi</em>")
        assert const_result == var_result
        assert const_result == "&lt;em&gt;hi&lt;/em&gt;"
