from textual.app import App, ComposeResult
from textual.color import Color
from textual.widget import Widget


class Base(Widget):
    DEFAULT_CSS = """
    Base {
        color: magenta;
    }
    """


class CustomWidget1(Base):
    DEFAULT_CSS = """
    CustomWidget1 {
        background: red
    }
    """


class CustomWidget2(CustomWidget1):
    DEFAULT_CSS = """
    CustomWidget2 {
        background: initial;
    }
    """


class CustomWidget3(CustomWidget2):
    pass


async def test_initial_default():
    class InitialApp(App):
        def compose(self) -> ComposeResult:
            yield Base(id="base")
            yield CustomWidget1(id="custom1")
            yield CustomWidget2(id="custom2")

    app = InitialApp()
    async with app.run_test():
        base = app.query_one("#base", Base)
        custom1 = app.query_one("#custom1", CustomWidget1)
        custom2 = app.query_one("#custom2", CustomWidget2)

        # No background set on base
        default_background = base.styles.background
        assert default_background == Color.parse("rgba(0,0,0,0)")
        # Customized background value, should be red
        assert custom1.styles.background == Color.parse("red")
        # Background has default value
        assert custom2.styles.background == default_background


async def test_initial():
    class InitialApp(App):
        CSS = """
        CustomWidget1 {
            color: red;
        }

        CustomWidget2 {
           color: initial;
        }

        CustomWidget3 {
            color: blue;
        }
        """

        def compose(self) -> ComposeResult:
            yield Base(id="base")
            yield CustomWidget1(id="custom1")
            yield CustomWidget2(id="custom2")
            yield CustomWidget3(id="custom3")

    app = InitialApp()
    async with app.run_test():
        base = app.query_one("#base")
        custom1 = app.query_one("#custom1")
        custom2 = app.query_one("#custom2")
        custom3 = app.query_one("#custom3")

        # Default color
        assert base.styles.color == Color.parse("magenta")

        # Explicitly set to red
        assert custom1.styles.color == Color.parse("red")

        # Set to initial, should be same as base
        assert custom2.styles.color == Color.parse("magenta")

        # Set to blue
        assert custom3.styles.color == Color.parse("blue")


async def test_none_removes_size_constraints():
    """Unlike initial, none overrides default limits.

    Regression test for https://github.com/Textualize/textual/issues/5309.
    """

    class Limited(Widget):
        """A widget whose default constraints override its requested size."""

        DEFAULT_CSS = """
        Limited {
            width: 18;
            height: 3;
            max-width: 10;
            min-height: 5;
        }
        """

    class LimitsApp(App):
        """Switch between explicit, default and unbounded sizes."""

        CSS = """
        Limited {
            max-width: none;
            min-height: none;
            transition: max_width 1s;
        }
        Limited.reset { max-width: initial; min-height: initial; }
        Limited.narrow { max-width: 5; }
        """

        def compose(self) -> ComposeResult:
            """Mount a widget with default size constraints."""
            yield Limited()

    async with LimitsApp().run_test() as pilot:
        widget = pilot.app.query_one(Limited)
        assert widget.size == (18, 3)

        widget.add_class("reset")
        await pilot.pause()
        assert widget.size == (10, 5)

        # A transition between numeric limits must not override a later none.
        widget.add_class("narrow")
        animator = pilot.app.animator
        assert animator.is_being_animated(widget.styles.base, "max_width")
        widget.remove_class("narrow", "reset")
        await pilot.pause()
        assert not animator.is_being_animated(widget.styles.base, "max_width")
        assert widget.size == (18, 3)
