import database

progress = database.get_subject_progress()

for subject in progress:
    print(subject)
