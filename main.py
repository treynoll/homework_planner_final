from dataclasses import dataclass
from datetime import date
from drafter import *
from bakery import assert_equal

set_website_title("Homework Planner")
set_site_information(
    author="Trey Noll",
    description="Organize all your school work all in one site.",
    sources="",
    planning=["Copy of CS1 Final Project 0_ Pick a Problem.docx", "Copy of CS1 Final Project 1_ Design.docx"],
    links=["https://treynoll.github.io/homework_planner_final/", "https://github.com/treynoll/homework_planner_final"]
)
hide_debug_information()
set_wesbite_framed(False)
# ---------------------------------------------------------------------------
# Theme: a "school notebook" look - navy, pencil yellow, and chalkboard green
# on a cream, paper-like background.
# ---------------------------------------------------------------------------
NAVY = "#1f3a5f"
NAVY_LIGHT = "#2f5586"
YELLOW = "#f6c945"
PAPER = "#fdf8ec"
CARD = "#ffffff"
INK = "#2b2b2b"
MUTED = "#6b7280"
GREEN = "#2e7d32"
GREEN_BG = "#e8f5e9"
RED = "#c62828"
RED_BG = "#fdecea"
AMBER = "#b26a00"
AMBER_BG = "#fff6e0"


@dataclass
class Assignment:
    """Store the information for one homework assignment."""
    assignment_name: str
    course_name: str
    due_date: str
    completed: bool


@dataclass
class Course:
    """Store the name of one course in the planner."""
    course_name: str


@dataclass
class State:
    """Store all information that the website needs between pages."""
    assignments: list[Assignment]
    courses: list[Course]
    student_name: str
    selected_course: str
    show_completed: bool


def course_names(state: State) -> list[str]:
    """Return the course names as strings for a dropdown menu."""
    names = []
    for course in state.courses:
        names.append(course.course_name)
    return names


def apply_theme() -> None:
    """Add the site-wide colors, fonts, and button styles."""
    rules = [
        ("body",
         "background-color: " + PAPER + "; color: " + INK + ";"
         "font-family: 'Trebuchet MS', 'Segoe UI', Arial, sans-serif;"
         "max-width: 820px; margin: 0 auto; padding: 16px;"
         "line-height: 1.5;"),
        ("h1, h2, h3",
         "color: " + NAVY + "; font-family: Georgia, 'Times New Roman', serif;"),
        ("button",
         "background-color: " + NAVY + "; color: white; border: none;"
         "border-radius: 8px; padding: 8px 14px; margin: 3px;"
         "font-size: 14px; cursor: pointer;"),
        ("button:hover",
         "background-color: " + NAVY_LIGHT + ";"),
        ("input[type=text]",
         "padding: 8px; border: 2px solid #cbd5e1; border-radius: 8px;"
         "margin: 4px 0 10px 0; width: 70%; font-size: 14px;"),
        ("select",
         "padding: 8px; border: 2px solid #cbd5e1; border-radius: 8px;"
         "margin: 4px 0 10px 0; font-size: 14px;"),
        ("input[type=checkbox]",
         "transform: scale(1.3); margin: 4px 8px 10px 0;"),
    ]
    try:
        for selector, css in rules:
            add_website_css(selector, css)
    except NameError:
        # Older Drafter versions do not have add_website_css; the page
        # still works, it just keeps the default look.
        pass


apply_theme()


def bold_text(text: str) -> Span:
    """Return bold text (works even if Drafter has no Bold component)."""
    return Span(text, style_font_weight="bold")


def banner(title: str, subtitle: str) -> Div:
    """Create the navy banner at the top of every page."""
    return Div(
        Header(title, style_color="white"),
        Span(subtitle),
        style_background_color=NAVY,
        style_color="white",
        style_padding="18px 22px",
        style_border_radius="14px",
        style_border_bottom="6px solid " + YELLOW,
        style_margin_bottom="12px"
    )

def add_navigation(content: list, show_home: bool = True) -> list:
    """Add navigation buttons to the page."""
    buttons = []

    if show_home:
        buttons.append(Button("🏠 Home", "home_page"))

    buttons.extend([
        Button("➕ Add Assignment", "add_assignment"),
        Button("📚 All Assignments", "all_assignments"),
        Button("✅ Completed", "completed_assignments"),
        Button("⚠️ Overdue", "overdue_assignments"),
        Button("🎒 Courses", "courses_page"),
        Button("📈 Progress", "progress_page")
    ])

    content.append(Div(
        *buttons,
        style_background_color="#e6edf7",
        style_padding="8px",
        style_border_radius="12px",
        style_margin_bottom="14px"
    ))
    return content


def is_valid_date(date_text: str) -> bool:
    """Check whether a date is entered in YYYY-MM-DD format."""
    try:
        date.fromisoformat(date_text)
        return True
    except ValueError:
        return False


def assignment_description(assignment: Assignment) -> str:
    """Create a readable description of an assignment."""
    if assignment.completed:
        status = "Completed"
    elif assignment.due_date < date.today().isoformat():
        status = "OVERDUE"
    else:
        status = "Not completed"

    return (assignment.assignment_name + " | " +
            assignment.course_name + " | Due: " +
            assignment.due_date + " | " + status)


def assignment_status(assignment: Assignment) -> str:
    """Return 'done', 'overdue', or 'pending' for an assignment."""
    if assignment.completed:
        return "done"
    if assignment.due_date < date.today().isoformat():
        return "overdue"
    return "pending"


def assignment_card(assignment: Assignment, index: int = -1) -> Div:
    """Create a colored card for one assignment.

    If index is 0 or more and the assignment is unfinished, the card
    also includes a Mark Completed button.
    """
    status = assignment_status(assignment)
    if status == "done":
        label, color, background = "✅ Completed", GREEN, GREEN_BG
    elif status == "overdue":
        label, color, background = "⚠️ OVERDUE", RED, RED_BG
    else:
        label, color, background = "📝 Not completed", AMBER, AMBER_BG

    parts = [
        bold_text(assignment.assignment_name),
        "\n",
        Span("📘 " + assignment.course_name + "   •   📅 Due: " +
             assignment.due_date, style_color=MUTED),
        "\n",
        Span(label, style_color=color, style_font_weight="bold"),
    ]
    if index >= 0 and not assignment.completed:
        parts.append("\n")
        parts.append(Button(
            "Mark Completed",
            "mark_completed",
            [Argument("assignment_index", index)]
        ))

    return Div(
        *parts,
        style_background_color=background,
        style_border_left="6px solid " + color,
        style_border_radius="10px",
        style_padding="10px 14px",
        style_margin="8px 0"
    )


def stat_card(label: str, value: str, color: str) -> Div:
    """Create a small summary box such as 'Overdue: 2'."""
    return Div(
        Span(value, style_font_size="28px", style_font_weight="bold",
             style_color=color),
        "\n",
        Span(label, style_color=MUTED),
        style_display="inline-block",
        style_background_color=CARD,
        style_border="2px solid #e5e7eb",
        style_border_top="5px solid " + color,
        style_border_radius="12px",
        style_padding="10px 22px",
        style_margin="6px 10px 6px 0",
        style_text_align="center"
    )


def panel(*items) -> Div:
    """Wrap content in a white, rounded panel like a sheet of paper."""
    return Div(
        *items,
        style_background_color=CARD,
        style_border="2px solid #e5e7eb",
        style_border_radius="12px",
        style_padding="14px 18px",
        style_margin="10px 0"
    )


def empty_message(text: str) -> Div:
    """Create a friendly message for pages with nothing to show yet."""
    return Div(
        text,
        style_color=MUTED,
        style_font_style="italic",
        style_padding="12px",
        style_border="2px dashed #cbd5e1",
        style_border_radius="10px",
        style_margin="8px 0"
    )


@route
def index(state: State) -> Page:
    """Open the website at the home page."""
    return home_page(state)


@route
def home_page(state: State) -> Page:
    """Display the home page and a short summary of the student's work."""
    total = len(state.assignments)
    completed_count = 0
    overdue_count = 0

    for assignment in state.assignments:
        if assignment.completed:
            completed_count = completed_count + 1
        elif assignment.due_date < date.today().isoformat():
            overdue_count = overdue_count + 1

    content = [
        banner("🎓 Homework Planner",
               "Welcome, " + state.student_name + "! Keep track of your "
               "assignments, courses, and due dates.")
    ]
    add_navigation(content, False)

    content.append(Div(
        stat_card("Total", str(total), NAVY),
        stat_card("Completed", str(completed_count), GREEN),
        stat_card("Overdue", str(overdue_count), RED)
    ))
    content.append(Span("Last selected course: " + state.selected_course,
                        style_color=MUTED))

    content.append(panel(
        bold_text("✏️ Change your name"),
        "\n",
        TextBox("student_name"),
        "\n",
        Button("Update Name", "update_student_name")
    ))

    content.append(Header("📅 Upcoming work"))

    found_upcoming = False
    for assignment in state.assignments:
        if not assignment.completed and assignment.due_date >= date.today().isoformat():
            content.append(assignment_card(assignment))
            found_upcoming = True

    if not found_upcoming:
        content.append(empty_message("You have no upcoming assignments. 🎉"))

    return Page(state, content)


@route
def add_assignment(state: State) -> Page:
    """Show a form where the student can enter a new assignment."""
    names = course_names(state)
    content = [banner("➕ Add an Assignment",
                      "Write it down now so you don't forget it later.")]
    add_navigation(content)

    if len(names) == 0:
        content.append(empty_message(
            "Please add a course before adding an assignment."))
        content.append(Button("Go to Courses", "courses_page"))
        return Page(state, content)

    content.append(panel(
        bold_text("Assignment name"),
        "\n",
        TextBox("assignment_name"),
        "\n",
        bold_text("Course"),
        "\n",
        SelectBox("course_name", names),
        "\n",
        bold_text("Due date (YYYY-MM-DD)"),
        "\n",
        TextBox("due_date", date.today().isoformat()),
        "\n",
        CheckBox("completed"),
        "Already completed?",
        "\n",
        Button("💾 Save Assignment", "save_assignment")
    ))
    return Page(state, content)


@route
def save_assignment(state: State, assignment_name: str,
                    course_name: str, due_date: str,
                    completed: bool) -> Page:
    """Validate and save the assignment entered by the student."""
    if assignment_name.strip() == "":
        content = [banner("Missing Assignment Name", "One quick fix needed."),
                   Div("Please enter an assignment name.",
                       style_background_color=RED_BG,
                       style_color=RED,
                       style_border_left="6px solid " + RED,
                       style_border_radius="10px",
                       style_padding="10px 14px",
                       style_margin="8px 0"),
                   Button("Go Back", "add_assignment")]
        return Page(state, content)

    if not is_valid_date(due_date):
        content = [banner("Date Format Error", "One quick fix needed."),
                   Div("Enter the due date as YYYY-MM-DD, for example 2026-11-20.",
                       style_background_color=RED_BG,
                       style_color=RED,
                       style_border_left="6px solid " + RED,
                       style_border_radius="10px",
                       style_padding="10px 14px",
                       style_margin="8px 0"),
                   Button("Try Again", "add_assignment")]
        return Page(state, content)

    new_assignment = Assignment(
        assignment_name.strip(), course_name, due_date, completed
    )
    state.assignments.append(new_assignment)
    state.selected_course = course_name
    return home_page(state)


@route
def all_assignments(state: State) -> Page:
    """Display every assignment and allow unfinished work to be completed."""
    content = [banner("📚 All Assignments", "Everything on your plate.")]
    add_navigation(content)

    if len(state.assignments) == 0:
        content.append(empty_message("You have not added any assignments yet."))
    else:
        for index in range(len(state.assignments)):
            content.append(assignment_card(state.assignments[index], index))

    return Page(state, content)


@route
def mark_completed(state: State, assignment_index: int) -> Page:
    """Mark the selected assignment as completed."""
    if 0 <= assignment_index < len(state.assignments):
        state.assignments[assignment_index].completed = True
    return all_assignments(state)


@route
def completed_assignments(state: State) -> Page:
    """Show only assignments that have been marked completed."""
    content = [banner("✅ Completed Assignments", "Nice work. Keep it up!")]
    add_navigation(content)

    found_completed = False
    for assignment in state.assignments:
        if assignment.completed:
            content.append(assignment_card(assignment))
            found_completed = True

    if not found_completed:
        content.append(empty_message("No completed assignments yet."))

    return Page(state, content)


@route
def overdue_assignments(state: State) -> Page:
    """Show unfinished assignments whose due dates have passed."""
    content = [banner("⚠️ Overdue Assignments",
                      "These need your attention first.")]
    add_navigation(content)

    found_overdue = False
    today = date.today().isoformat()

    for assignment in state.assignments:
        if not assignment.completed and assignment.due_date < today:
            content.append(assignment_card(assignment))
            found_overdue = True

    if not found_overdue:
        content.append(empty_message("You have no overdue assignments. 🎉"))

    return Page(state, content)


@route
def courses_page(state: State) -> Page:
    """Display the courses and provide a form to add another course."""
    content = [banner("🎒 My Courses", "The classes you are keeping track of.")]
    add_navigation(content)

    if len(state.courses) == 0:
        content.append(empty_message("No courses have been added."))
    else:
        for course in state.courses:
            content.append(Div(
                "📘 " + course.course_name,
                style_background_color=CARD,
                style_border_left="6px solid " + NAVY,
                style_border_radius="10px",
                style_padding="10px 14px",
                style_margin="8px 0",
                style_font_weight="bold"
            ))

    content.append(panel(
        bold_text("Add a course"),
        "\n",
        TextBox("new_course_name"),
        "\n",
        Button("Add Course", "add_course")
    ))
    return Page(state, content)


@route
def add_course(state: State, new_course_name: str) -> Page:
    """Add a new course if its name is not blank or already listed."""
    cleaned_name = new_course_name.strip()

    if cleaned_name != "":
        already_exists = False
        for course in state.courses:
            if course.course_name.lower() == cleaned_name.lower():
                already_exists = True

        if not already_exists:
            state.courses.append(Course(cleaned_name))

    return courses_page(state)


@route
def progress_page(state: State) -> Page:
    """Calculate and display the student's assignment completion progress."""
    total = len(state.assignments)
    completed_count = 0

    for assignment in state.assignments:
        if assignment.completed:
            completed_count = completed_count + 1

    if total == 0:
        percentage = 0
    else:
        percentage = round(completed_count / total * 100)

    progress_bar = Div(
        Div(
            style_width=str(percentage) + "%",
            style_height="22px",
            style_background_color=GREEN,
            style_border_radius="12px"
        ),
        style_width="100%",
        style_background_color="#e5e7eb",
        style_border_radius="12px",
        style_margin="10px 0"
    )

    content = [banner("📈 My Progress", "See how far you have come.")]
    add_navigation(content)
    content.append(Div(
        stat_card("Completed", str(completed_count), GREEN),
        stat_card("Total", str(total), NAVY),
        stat_card("Completion", str(percentage) + "%", AMBER)
    ))
    content.append(panel(bold_text("Overall progress"), progress_bar))
    return Page(state, content)


@route
def update_student_name(state: State, student_name: str) -> Page:
    """Update the student's name on the home page."""
    cleaned_name = student_name.strip()

    if cleaned_name != "":
        state.student_name = cleaned_name

    return home_page(state)


# Test course_names
test_state = State(
    assignments=[],
    courses=[Course("CISC106"), Course("Math")],
    student_name="Student",
    selected_course="CISC106",
    show_completed=False
)

assert_equal(course_names(test_state), ["CISC106", "Math"])


# Test valid dates
assert_equal(is_valid_date("2026-11-20"), True)
assert_equal(is_valid_date("11/20/2026"), False)
assert_equal(is_valid_date("2026-15-20"), False)


# Test completed assignments
test_assignment = Assignment(
    "Homework 1", "CISC106", "2026-11-20", True
)

assert_equal(
    assignment_description(test_assignment),
    "Homework 1 | CISC106 | Due: 2026-11-20 | Completed"
)


# Test unfinished future assignments
test_assignment2 = Assignment(
    "Homework 2",
    "Math",
    "2099-12-20",
    False
)

assert_equal(
    assignment_description(test_assignment2),
    "Homework 2 | Math | Due: 2099-12-20 | Not completed"
)


# Test assignment_status
assert_equal(assignment_status(test_assignment), "done")
assert_equal(assignment_status(test_assignment2), "pending")
assert_equal(
    assignment_status(Assignment("Old", "Math", "2000-01-01", False)),
    "overdue"
)

hide_debug_information()
# The initial state includes a few example courses.
# The student can add or change courses from the Courses page.
'''Used the if statement to make sure the server is ran after the unit test'''
if __name__ == "__main__":
    start_server(
        State(
            assignments=[],
            courses=[
                Course("CISC106"),
                Course("Math"),
                Course("Chemistry")
            ],
            student_name="Student",
            selected_course="CISC106",
            show_completed=False
        ),
        port=8001,
        site_title="Homework Planner"
    )

