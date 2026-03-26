import pandas as pd

def verify_data():
    volunteers = pd.read_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_data.csv")
    events = pd.read_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\realistic_events.csv")
    registrations = pd.read_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_registrations.csv")
    attendance = pd.read_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_attendance.csv")
    ratings = pd.read_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_ratings.csv")

    print("--- Data Verification Summary ---")
    print(f"Volunteers: {len(volunteers)}")
    print(f"Events: {len(events)}")
    print(f"Registrations: {len(registrations)}")
    print(f"Attendance: {len(attendance)}")
    print(f"Ratings: {len(ratings)}")
    
    # Check Record Counts
    if len(attendance) >= 2000:
        print("[PASS] Attendance record count >= 2000")
    else:
        print(f"[FAIL] Attendance record count is {len(attendance)}")

    # Check Volunteer Column 'age'
    if 'age' in volunteers.columns:
        print("[PASS] 'age' column exists in volunteers")
    else:
        print("[FAIL] 'age' column missing in volunteers")

    # Relational Checks
    v_ids = set(volunteers['volunteer_id'])
    e_ids = set(events['event_id'])
    
    missing_v_att = attendance[~attendance['volunteer_id'].isin(v_ids)]
    missing_e_att = attendance[~attendance['event_id'].isin(e_ids)]
    
    if len(missing_v_att) == 0 and len(missing_e_att) == 0:
        print("[PASS] Attendance relational integrity maintained")
    else:
        print(f"[FAIL] Foreign key issues in Attendance: {len(missing_v_att)} bad V_IDs, {len(missing_e_att)} bad E_IDs")

    missing_v_rat = ratings[~ratings['volunteer_id'].isin(v_ids)]
    missing_e_rat = ratings[~ratings['event_id'].isin(e_ids)]
    
    if len(missing_v_rat) == 0 and len(missing_e_rat) == 0:
        print("[PASS] Ratings relational integrity maintained")
    else:
        print(f"[FAIL] Foreign key issues in Ratings: {len(missing_v_rat)} bad V_IDs, {len(missing_e_rat)} bad E_IDs")

    # Business Logic Checks
    late_present_ids = set(attendance[attendance['attendance_status'].isin(['Present', 'Late'])][['volunteer_id', 'event_id']].itertuples(index=False, name=None))
    rating_pairs = set(ratings[['volunteer_id', 'event_id']].itertuples(index=False, name=None))
    
    invalid_ratings = rating_pairs - late_present_ids
    if len(invalid_ratings) == 0:
        print("[PASS] Ratings only given by Present/Late volunteers")
    else:
        print(f"[FAIL] {len(invalid_ratings)} ratings from Absent/Excused/Unattended volunteers")

if __name__ == "__main__":
    verify_data()
