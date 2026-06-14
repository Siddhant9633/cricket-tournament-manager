import os
import mysql.connector
import datetime
import random

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),
    'database': 'cricket_tournament'
}

def main():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT venue_id FROM Venues")
    all_venues = [v['venue_id'] for v in cursor.fetchall()]
    base_date = datetime.date.today()
    
    knockouts = [
        ('Semi-Final', base_date + datetime.timedelta(days=6)),
        ('Semi-Final', base_date + datetime.timedelta(days=7)),
        ('Final', base_date + datetime.timedelta(days=10))
    ]
    
    for m_type, m_date in knockouts:
        v = random.choice(all_venues)
        # team1_id and team2_id are NULL
        cursor.execute("""
            INSERT INTO Matches (team1_id, team2_id, venue_id, match_date, match_type, status)
            VALUES (NULL, NULL, %s, %s, %s, 'Scheduled')
        """, (v, m_date, m_type))
        
    conn.commit()
    conn.close()
    print("Knockout matches added to the schedule.")

if __name__ == '__main__':
    main()
