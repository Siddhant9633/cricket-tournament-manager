import os
import mysql.connector
import datetime

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),
    'database': 'cricket_tournament'
}

def main():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)
    
    # Get all matches ordered by ID
    cursor.execute("SELECT match_id, status FROM Matches ORDER BY match_id ASC")
    matches = cursor.fetchall()
    
    # We want today to correspond roughly to the first 'Ongoing' match
    # Find index of first ongoing match
    ongoing_index = 0
    for i, m in enumerate(matches):
        if m['status'] == 'Ongoing':
            ongoing_index = i
            break
            
    # If no ongoing match, just start 12 days ago
    if ongoing_index == 0:
        ongoing_index = 12
        
    today = datetime.date.today()
    start_date = today - datetime.timedelta(days=ongoing_index)
    
    # One match per day
    for i, m in enumerate(matches):
        match_date = start_date + datetime.timedelta(days=i)
        
        # If the match date is after today, it shouldn't be 'Completed' or 'Ongoing'
        # Actually, let's auto-fix statuses to be completely logical:
        # Before today -> Completed
        # Today -> Ongoing
        # After today -> Scheduled
        
        status = 'Scheduled'
        if match_date < today:
            status = 'Completed'
        elif match_date == today:
            status = 'Ongoing'
            
        cursor.execute("""
            UPDATE Matches 
            SET match_date = %s, status = %s
            WHERE match_id = %s
        """, (match_date, status, m['match_id']))
        
    conn.commit()
    conn.close()
    print("Match dates and sequence fixed successfully. One match per day.")

if __name__ == '__main__':
    main()
