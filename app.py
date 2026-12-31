import streamlit as stl
import database

database.create_tables()
database.add_status_column()

stl.title("StudyDock")
stl.write("Your personal learning progress Tracker.")
stl.sidebar.title("StudyDock")

page = stl.sidebar.selectbox(
    "Choose a page",
    ["Dashboard", "Progress", "Subjects",
        "Assignments", "Study Sessions"]
)
if page == "Dashboard":
    stl.title("Dashboard")

    total_subjects = database.get_total_subjects()
    total_chapters = database.get_total_chapters()
    completed_chapters = database.get_completed_chapters()
    col1, col2, col3 = stl.columns(3)
    col1.metric("Total Subjects", total_subjects)
    col2.metric("Total Chapters", total_chapters)
    col3.metric("Completed Chapters", completed_chapters)

    if total_chapters > 0:
        progress = completed_chapters / total_chapters
    else:
        progress = 0

    stl.write("Overall Academic Progress")
    stl.progress(progress)
    stl.write(f"{progress * 100:.1f}% completed")

    stl.subheader("Subject-wise Progress")

    subject_progress = database.get_subject_progress()

    for subject in subject_progress:
        subject_name = subject[0]
        total = subject[1]
        completed = subject[2]

        if total > 0:
            subject_percentage = completed / total
        else:
            subject_percentage = 0

        stl.write(subject_name)
        stl.progress(subject_percentage)
        stl.write(f"{completed}/{total} chapters completed")

    stl.subheader("Chapter Completion Chart")

    for subject in subject_progress:
        name = subject[0]
        total = subject[1]
        completed = subject[2]
        remaining = total - completed

        stl.write(f"**{name}**")
        stl.write(f"Completed: {completed} | Remaining: {remaining}")

        if total > 0:
            stl.progress(completed / total)
        else:
            stl.info("No chapters added yet.")

elif page == "Progress":
    stl.title("Progress")

    chapters = database.get_chapters()
    for chapter in chapters:
        stl.write(
            f"{chapter[2]} | Current Status: {chapter[3]}"
        )

    if chapters:
        chapter_name = [chapter[2] for chapter in chapters]
        selected_chapter = stl.selectbox(
            "Choose a chapter",
            chapter_name
        )
        chapter_id = next(
            chapter[0]
            for chapter in chapters
            if chapter[2] == selected_chapter
        )

        new_status = stl.selectbox(
            "Update chapter Status",
            [
                "NOT STARTED",
                "Learning",
                "Completed",
                "Needs Revision",
                "Difficult / Struggling"
            ]
        )

        if stl.button("Update Progress"):
            database.update_chapter_status(chapter_id, new_status)
            stl.success("Progress updated")
            stl.rerun()

        stl.subheader("Progress History")
        history = database.get_progress_history(chapter_id)

        if history:
            for record in history:
                stl.write(
                    f"{record[0]}→ {record[1]} | {record[2]}"
                )
        else:
            stl.info("No progress history yet.")


elif page == "Subjects":
    stl.title("Subjects")

    subjects = database.get_subjects()

    subject_name = stl.text_input("Enter subject name")

    if stl.button("Add subject"):
        if subject_name.strip():
            database.add_subject(subject_name)
            stl.success("subject added successfully")
            stl.rerun()
        else:
            stl.warning("Please enter a subject name")

    for subject in subjects:
        col1, col2 = stl.columns([3, 1])

        col1.write(subject[1])
        col2.write(f"ID:{subject[0]}")

    if subjects:
        subject_name = [subject[1] for subject in subjects]

        selected_subject = stl.selectbox(
            "Chose a subject",
            subject_name
        )
        subject_id = next(
            subject[0]
            for subject in subjects
            if subject[1] == selected_subject
        )
        stl.write("Selected subject ID: ", subject_id)

        chapter_name = stl.text_input("Enter chapter name")

        if stl.button("Add chapter"):
            if chapter_name.strip():
                database.add_chapter(subject_id, chapter_name)
                stl.success("Chapter added successfully")
                stl.rerun()

            else:
                stl.warning("Please enter a chapter name")
        stl.subheader("Your Chapters")

        chapters = database.get_chapters_by_subject(subject_id)

        for chapter in chapters:
            stl.write(
                f"📖 {chapter[2]} | Status: {chapter[3]}"
            )

elif page == "Study Sessions":
    stl.title("Study Sessions")

    subjects = database.get_subjects()

    if subjects:
        subject_names = [subject[1] for subject in subjects]

        selected_subject = stl.selectbox(
            "Choose Subject",
            subject_names
        )

        subject_id = next(
            subject[0]
            for subject in subjects
            if subject[1] == selected_subject
        )

        chapters = database.get_chapters_by_subject(subject_id)

        chapter_options = ["No specific chapter"] + [
            chapter[2] for chapter in chapters
        ]

        selected_chapter = stl.selectbox(
            "Choose Chapter",
            chapter_options
        )

        if selected_chapter == "No specific chapter":
            chapter_id = None
        else:
            chapter_id = next(
                chapter[0]
                for chapter in chapters
                if chapter[2] == selected_chapter
            )

        study_date = stl.date_input("Study Date")

        duration = stl.number_input(
            "Duration (minutes)",
            min_value=1,
            max_value=600,
            value=30
        )

        notes = stl.text_area("What did you study?")

        if stl.button("Save Study Session"):
            database.add_study_session(
                subject_id,
                chapter_id,
                str(study_date),
                duration,
                notes
            )

            stl.success("Study session saved!")
            stl.rerun()

    else:
        stl.info("Add a subject first.")

    stl.divider()
    stl.subheader("Your Study Sessions")

    sessions = database.get_study_sessions()

    if sessions:
        for session in sessions:
            stl.write(f"📚 Subject: {session[1]}")
            stl.write(f"Date: {session[2]}")
            stl.write(f"Duration: {session[3]} minutes")
            stl.write(f"Notes: {session[4]}")
            stl.divider()
    else:
        stl.info("No study sessions recorded yet")
elif page == "Assignments":
    stl.title("Assignments")
    subjects = database.get_subjects()

    if subjects:
        subject_names = [subject[1] for subject in subjects]

        selected_subject = stl.selectbox(
            "Choose Subject",
            subject_names
        )

        subject_id = next(
            subject[0]
            for subject in subjects
            if subject[1] == selected_subject
        )

        assignment_title = stl.text_input("Assignment Title")

        due_date = stl.date_input("Due Date")

        priority = stl.selectbox(
            "Priority",
            ["Low", "Medium", "High"]
        )

        if stl.button("Add Assignment"):
            if assignment_title.strip():
                database.add_assignment(
                    assignment_title,
                    subject_id,
                    str(due_date),
                    priority
                )
                stl.success("Assignment added")
                stl.rerun()

            else:
                stl.warning("Enter an assignment title.")
        else:
            stl.info("Add a subject first,")

        stl.subheader("Your Assignments")

    assignments = database.get_assignments()

    if assignments:
        for assignment in assignments:
            stl.write(f"📚 {assignment[1]}")
            stl.write(f"Subject: {assignment[2]}")
            stl.write(f"Due Date: {assignment[3]}")
            stl.write(f"Priority: {assignment[4]}")
            stl.write(f"Status: {assignment[5]}")
            new_status = stl.selectbox(
                "Update Status",
                ["Pending", "In Progress", "Completed"],
                key=f"status_{assignment[0]}"
            )

            if stl.button("Save Status", key=f"save_{assignment[0]}"):
                database.update_assignment_status(
                    assignment[0],
                    new_status
                )

                stl.success("Assignment status updated!")
                stl.rerun()
            stl.divider()
    else:
        stl.info("No assignments added yet")
