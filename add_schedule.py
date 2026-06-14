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
    
    cursor.execute("SELECT team_id FROM Teams")
    all_teams = [t['team_id'] for t in cursor.fetchall()]
    
    cursor.execute("SELECT venue_id FROM Venues")
    all_venues = [v['venue_id'] for v in cursor.fetchall()]
    
    base_date = datetime.date.today()
    
    # 2 Ongoing matches (Today)
    for _ in range(2):
        t1, t2 = random.sample(all_teams, 2)
        v = random.choice(all_venues)
        cursor.execute("""
            INSERT INTO Matches (team1_id, team2_id, venue_id, match_date, match_type, status)
            VALUES (%s, %s, %s, %s, 'League', 'Ongoing')
        """, (t1, t2, v, base_date))
        
    # 4 Scheduled matches (Next 4 days)
    for i in range(1, 5):
        t1, t2 = random.sample(all_teams, 2)
        v = random.choice(all_venues)
        m_date = base_date + datetime.timedelta(days=i)
        cursor.execute("""
            INSERT INTO Matches (team1_id, team2_id, venue_id, match_date, match_type, status)
            VALUES (%s, %s, %s, %s, 'League', 'Scheduled')
        """, (t1, t2, v, m_date))
        
    conn.commit()
    conn.close()
    print("Scheduled and Ongoing matches successfully added.")

if __name__ == '__main__':
    main()
