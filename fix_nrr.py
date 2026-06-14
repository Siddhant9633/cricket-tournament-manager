import os
import mysql.connector

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),
    'database': 'cricket_tournament'
}

def parse_overs(overs_str):
    if not overs_str: return 0.0
    o = float(overs_str)
    full_overs = int(o)
    balls = (o - full_overs) * 10
    return full_overs + (balls / 6.0)

def main():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT team_id FROM Teams")
    teams = [t['team_id'] for t in cursor.fetchall()]
    
    for t_id in teams:
        # Runs Scored
        cursor.execute("SELECT IFNULL(SUM(runs_scored), 0) as r FROM BattingScorecard WHERE team_id=%s", (t_id,))
        runs_scored = cursor.fetchone()['r']
        
        # Overs Faced
        # Get all match_ids where team played
        cursor.execute("SELECT match_id FROM Matches WHERE team1_id=%s OR team2_id=%s", (t_id, t_id))
        matches = [m['match_id'] for m in cursor.fetchall()]
        
        overs_faced = 0.0
        if matches:
            format_strings = ','.join(['%s'] * len(matches))
            # overs bowled by opposition
            cursor.execute(f"SELECT overs_bowled FROM BowlingScorecard WHERE match_id IN ({format_strings}) AND team_id != %s", (*matches, t_id))
            for row in cursor.fetchall():
                overs_faced += parse_overs(row['overs_bowled'])
                
        # Runs Conceded & Overs Bowled
        cursor.execute("SELECT IFNULL(SUM(runs_given), 0) as r FROM BowlingScorecard WHERE team_id=%s", (t_id,))
        runs_conceded = float(cursor.fetchone()['r'])
        
        cursor.execute("SELECT overs_bowled FROM BowlingScorecard WHERE team_id=%s", (t_id,))
        overs_bowled = 0.0
        for row in cursor.fetchall():
            overs_bowled += parse_overs(row['overs_bowled'])
            
        nrr = 0.0
        if overs_faced > 0 and overs_bowled > 0:
            rate_for = float(runs_scored) / overs_faced
            rate_against = runs_conceded / overs_bowled
            nrr = rate_for - rate_against
            
        cursor.execute("UPDATE PointsTable SET nrr=%s WHERE team_id=%s", (nrr, t_id))
        conn.commit()
        print(f"Team {t_id}: NRR updated to {nrr:.3f} (Scored: {runs_scored}/{overs_faced:.1f}, Conceded: {runs_conceded}/{overs_bowled:.1f})")

    conn.close()
    
if __name__ == '__main__':
    main()
