import os
import mysql.connector

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),
    'database': 'cricket_tournament'
}

def main():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)

    # Reset all points table metrics to 0
    cursor.execute("""
        UPDATE PointsTable 
        SET played = 0, won = 0, lost = 0, no_result = 0, points = 0, nrr = 0.000
    """)
    
    # Fetch all completed or no-result matches
    cursor.execute("""
        SELECT team1_id, team2_id, winner_id, status 
        FROM Matches 
        WHERE status IN ('Completed', 'No Result')
    """)
    matches = cursor.fetchall()
    
    # Dictionary to keep track of team metrics
    # structure: {team_id: {'played': 0, 'won': 0, 'lost': 0, 'no_result': 0, 'points': 0}}
    metrics = {}
    
    cursor.execute("SELECT team_id FROM Teams")
    teams = cursor.fetchall()
    for t in teams:
        metrics[t['team_id']] = {'played': 0, 'won': 0, 'lost': 0, 'no_result': 0, 'points': 0}
        
    for m in matches:
        t1 = m['team1_id']
        t2 = m['team2_id']
        
        metrics[t1]['played'] += 1
        metrics[t2]['played'] += 1
        
        if m['status'] == 'Completed':
            if m['winner_id'] == t1:
                metrics[t1]['won'] += 1
                metrics[t1]['points'] += 2
                metrics[t2]['lost'] += 1
            elif m['winner_id'] == t2:
                metrics[t2]['won'] += 1
                metrics[t2]['points'] += 2
                metrics[t1]['lost'] += 1
            else: # tie
                metrics[t1]['no_result'] += 1
                metrics[t1]['points'] += 1
                metrics[t2]['no_result'] += 1
                metrics[t2]['points'] += 1
        elif m['status'] == 'No Result':
            metrics[t1]['no_result'] += 1
            metrics[t1]['points'] += 1
            metrics[t2]['no_result'] += 1
            metrics[t2]['points'] += 1
            
    # Update PointsTable
    for t_id, m in metrics.items():
        cursor.execute("""
            UPDATE PointsTable 
            SET played=%s, won=%s, lost=%s, no_result=%s, points=%s
            WHERE team_id=%s
        """, (m['played'], m['won'], m['lost'], m['no_result'], m['points'], t_id))
        
    conn.commit()
    conn.close()
    print("Points table successfully recalculated.")

if __name__ == '__main__':
    main()
