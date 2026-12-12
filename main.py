from drafter import *
from dataclasses import dataclass
from datetime import datetime
import calendar


# The Event dataclass stores the information for one calendar event.
@dataclass
class Event:
    date: str
    title: str
    description: str


# The State dataclass stores information that the whole website needs.
@dataclass
class State:
    events: list
    message: str
    search_history: list
    selected_date: str


# This is the homepage and the main menu for the calendar.
@route
def index(state: State) -> Page:
    return Page(state, [
        Header("Calendar"),
        "This is your personal calendar! Keep track of assignments, meetings, and other events.",
        HorizontalRule(),

        Header("Calendar Menu", 2),

        Button("Add an Event", "add_page"),
        Button("View All Events", "view_all"),
        Button("View Events on a Specific Day", "day_page"),
        Button("Search for an Event", "search_page"),
        Button("Delete an Event", "delete_page"),
        Button("View Search History", "history_page"),

        # NEW: Button to access the monthly grid calendar.
        Button("View Monthly Calendar", "month_page"),

        HorizontalRule(),
        "Total Events: " + str(len(state.events)),
        state.message
    ])


# This page asks the user for the information needed to add an event.
@route
def add_page(state: State) -> Page:
    return Page(state, [
        Header("Add a Event"),

        "Enter the date (MM-DD-YYYY):",
        TextBox("event_date"),

        "Enter the title of that event:",
        TextBox("event_title"),

        "Enter the description:",
        TextArea("event_description"),

        Button("Add Event", "add_event"),
        Button("Return Home", "index")
    ])


# This route checks the information and adds the event to the calendar.
@route
def add_event(state: State, event_date: str,
              event_title: str,
              event_description: str) -> Page:

    # try/except checks whether the date follows the required format.
    # If strptime cannot read the date, Python raises a ValueError.
    # Catching it lets the website show a message instead of stopping.
    try:
        datetime.strptime(event_date, "%m-%d-%Y")
    except ValueError:
        state.message = "Please enter a valid date using MM-DD-YYYY."
        return add_page(state)

    if event_title.strip() == "":
        state.message = "Please enter an event title."
        return add_page(state)

    new_event = Event(
        event_date,
        event_title,
        event_description
    )

    # This while loop checks whether an event with the same date and
    # title is already in the list. If it is, the old event is updated.
    found = False
    i = 0

    while i < len(state.events):
        if (state.events[i].date == event_date and
                state.events[i].title.lower() == event_title.lower()):
            state.events[i] = new_event
            found = True

        i = i + 1

    # If the event was not already in the calendar, add it to the list.
    if found == False:
        state.events.append(new_event)

    state.message = "Event added successfully!"
    return index(state)


# This page displays every event currently stored in the calendar.
@route
def view_all(state: State) -> Page:
    contents = [
        Header("All Calendar Events")
    ]

    if len(state.events) == 0:
        contents.append("There are no events yet. You should add one!")
    else:
        # This loop visits each Event instance and displays its details.
        for event in state.events:
            contents.append(HorizontalRule())
            contents.append("Date: " + event.date)
            contents.append("Title: " + event.title)
            contents.append("Description: " + event.description)

    contents.append(HorizontalRule())
    contents.append(Button("Return Home", "index"))

    return Page(state, contents)


# This page asks which date the user wants to look up.
@route
def day_page(state: State) -> Page:
    return Page(state, [
        Header("View Events by Date"),
        "Enter the day you want to view (MM-DD-YYYY):",
        TextBox("selected_date"),
        Button("Find Events", "view_day"),
        Button("Return Home", "index")
    ])


# This route displays the events scheduled for the selected date.
@route
def view_day(state: State, selected_date: str) -> Page:

    # Save the date in State so the website remembers the last date viewed.
    state.selected_date = selected_date

    # Check the date format before searching the event list.
    try:
        datetime.strptime(selected_date, "%m-%d-%Y")
    except ValueError:
        state.message = "Please enter a valid date using MM-DD-YYYY."
        return day_page(state)

    contents = [
        Header("Events for " + selected_date)
    ]

    found = False

    for event in state.events:
        if event.date == selected_date:
            contents.append(HorizontalRule())
            contents.append("Title: " + event.title)
            contents.append("Description: " + event.description)
            found = True

    if found == False:
        contents.append("No events found for this day.")

    state.message = "Last date viewed: " + state.selected_date
    contents.append(Button("Return Home", "index"))

    return Page(state, contents)


# This page asks the user for a word or phrase to search for in event titles.
@route
def search_page(state: State) -> Page:
    return Page(state, [
        Header("Search Events"),
        "Enter a word or phrase from an event title:",
        TextBox("search_text"),
        Button("Search", "search_event"),
        Button("Return Home", "index")
    ])


# This route searches event titles and saves the search in search history.
@route
def search_event(state: State, search_text: str) -> Page:

    contents = [
        Header("Search Results")
    ]

    if search_text.strip() == "":
        state.message = "Please enter a word or phrase to search for."
        contents.append(state.message)
        contents.append(Button("Return Home", "index"))
        return Page(state, contents)

    # Store each search so the user can review previous searches later.
    state.search_history.append(search_text)

    found = False

    for event in state.events:
        if search_text.lower() in event.title.lower():
            contents.append(HorizontalRule())
            contents.append("Title: " + event.title)
            contents.append("Date: " + event.date)
            contents.append("Description: " + event.description)
            found = True

    if found == False:
        contents.append("No matching events were found.")
        state.message = "No matching events were found."
    else:
        state.message = "Search completed successfully!"

    contents.append(Button("Return Home", "index"))
    return Page(state, contents)


# This page lets the user enter the title and date of an event to delete.
@route
def delete_page(state: State) -> Page:
    contents = [
        Header("Delete an Event")
    ]

    if len(state.events) == 0:
        contents.append("There are no events to delete.")
    else:
        contents.append("Enter the exact event title:")
        contents.append(TextBox("delete_title"))

        contents.append("Enter the event date (MM-DD-YYYY):")
        contents.append(TextBox("delete_date"))

        contents.append(Button("Delete Event", "delete_event"))

    contents.append(Button("Return Home", "index"))
    return Page(state, contents)


# This route finds the matching event and removes it from the list.
@route
def delete_event(state: State, delete_title: str,
                 delete_date: str) -> Page:

    found = False
    i = 0

    # Search through the list by index so the matching event can be removed.
    while i < len(state.events):
        if (state.events[i].title.lower() == delete_title.lower() and
                state.events[i].date == delete_date):
            state.events.pop(i)
            found = True
            break

        i = i + 1

    if found == True:
        state.message = "Event deleted successfully!"
    else:
        state.message = "Event could not be found."

    return index(state)


# This page displays the searches the user has made during this session.
@route
def history_page(state: State) -> Page:
    contents = [
        Header("Previous Searches")
    ]

    if len(state.search_history) == 0:
        contents.append("You have not searched for anything yet.")
    else:
        # Display each saved search from the search_history list.
        for search in state.search_history:
            contents.append(search)
            contents.append(HorizontalRule())

    contents.append(Button("Return Home", "index"))
    return Page(state, contents)


# ============================================================
# NEW MONTHLY CALENDAR FEATURE
# ============================================================


# This page asks the user which month and year they want to view.
@route
def month_page(state: State) -> Page:
    return Page(state, [
        Header("View Monthly Calendar"),

        "Enter the month and year you want to view (MM-YYYY):",
        TextBox("month_year"),

        Button("View Calendar", "view_month"),
        Button("Return Home", "index")
    ])


# This route creates and displays the monthly calendar grid.
@route
def view_month(state: State, month_year: str) -> Page:

    # Check whether the user entered a valid month and year.
    try:
        selected_month = datetime.strptime(month_year, "%m-%Y")

        # Make sure the user entered MM-YYYY.
        if len(month_year) != 7 or month_year[2] != "-":
            raise ValueError

    except ValueError:
        state.message = "Please enter a valid month using MM-YYYY."
        return month_page(state)

    # Extract the month and year from the user's input.
    month = selected_month.month
    year = selected_month.year

    # Get the name of the month for the calendar heading.
    month_name = selected_month.strftime("%B %Y")

    # Create the calendar object for the selected month.
    month_calendar = calendar.monthcalendar(year, month)

    # These are the seven columns of the calendar.
    calendar_rows = []

    # Visit each week in the selected month.
    for week in month_calendar:

        week_row = []

        # Visit each day of the week.
        for day in week:

            # A zero represents a day outside the selected month.
            if day == 0:
                week_row.append("")

            else:
                # Start the calendar square with the day number.
                day_text = str(day)

                # Check whether any events occur on this date.
                for event in state.events:

                    event_date = datetime.strptime(
                        event.date, "%m-%d-%Y"
                    )

                    if (event_date.day == day and
                            event_date.month == month and
                            event_date.year == year):

                        # Add the event title to the calendar square.
                        day_text = day_text + " - " + event.title

                week_row.append(day_text)

        # Add the completed week to the calendar.
        calendar_rows.append(week_row)

    # Display the calendar as a seven-column table.
    contents = [
        Header(month_name),
        HorizontalRule(),
        Table(
            calendar_rows,
            ["Sunday", "Monday", "Tuesday", "Wednesday",
             "Thursday", "Friday", "Saturday"]
        ),
        HorizontalRule()
    ]

    # Display a message if the month has no scheduled events.
    has_events = False

    for event in state.events:
        event_date = datetime.strptime(event.date, "%m-%d-%Y")

        if event_date.month == month and event_date.year == year:
            has_events = True

    if has_events == False:
        contents.append("There are no events scheduled for this month.")

    contents.append(Button("Choose Another Month", "month_page"))
    contents.append(Button("Return Home", "index"))

    return Page(state, contents)


# Start the website with an empty calendar and empty search history.
start_server(
    State([], "Welcome to your calendar!", [], ""),
    site_title="My Calendar"
)

