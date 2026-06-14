import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from mysql.connector import Error
from functools import wraps

app = Flask(__name__)
app.secret_key = 'cricket_secret_key'

# ─── DB CONFIG — change these to match your MySQL setup ───────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),      # <-- change this
    'database': 'cricket_tournament'  # <-- change this if different
}

def get_db():
    """Return a fresh MySQL connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"DB Connection Error: {e}")
        return None

def query(sql, params=None, fetchone=False):
    """Run a SELECT query and return results."""
    conn = get_db()
    if not conn:
        return [] if not fetchone else None
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, params or ())
    result = cursor.fetchone() if fetchone else cursor.fetchall()
    conn.close()
    return result

def execute(sql, params=None):
    """Run INSERT/UPDATE/DELETE. Returns (success: bool, error: str)."""
    conn = get_db()
    if not conn:
        return False, "Database connection failed"
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        conn.commit()
        conn.close()
        return True, None
    except Error as e:
        conn.close()
        return False, str(e)


# ─── AUTHENTICATION ───────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin privileges required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = query("SELECT * FROM Users WHERE username=%s AND password=%s", (username, password), fetchone=True)
        if user:
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('Logged in successfully.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid credentials.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('login'))

@app.route('/points-table')
@login_required
def points_table():
    standings = query("SELECT * FROM vw_Standings")
    return render_template('points_table.html', standings=standings)

@app.route('/schedule')
@login_required
def schedule():
    rows = query("""
        SELECT m.match_id, t1.team_name AS team1, t2.team_name AS team2,
               v.venue_name, m.match_date, m.match_type, m.status,
               tw.team_name AS winner, m.result_margin
        FROM Matches m
        LEFT JOIN Teams t1  ON m.team1_id  = t1.team_id
        LEFT JOIN Teams t2  ON m.team2_id  = t2.team_id
        JOIN Venues v  ON m.venue_id  = v.venue_id
        LEFT JOIN Teams tw ON m.winner_id = tw.team_id
        ORDER BY m.match_date ASC, m.match_id ASC
    """)
    return render_template('schedule.html', matches=rows)

@app.route('/architecture')
@admin_required
def architecture():
    return render_template('architecture.html')

# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
@login_required
def index():
    ongoing_matches = query("""
        SELECT m.match_id, t1.team_name AS team1, t2.team_name AS team2, v.venue_name, m.match_date
        FROM Matches m
        JOIN Teams t1 ON m.team1_id = t1.team_id
        JOIN Teams t2 ON m.team2_id = t2.team_id
        JOIN Venues v ON m.venue_id = v.venue_id
        WHERE m.status = 'Ongoing'
        ORDER BY m.match_date
    """)
    upcoming_matches = query("""
        SELECT m.match_id, t1.team_name AS team1, t2.team_name AS team2, v.venue_name, m.match_date
        FROM Matches m
        JOIN Teams t1 ON m.team1_id = t1.team_id
        JOIN Teams t2 ON m.team2_id = t2.team_id
        JOIN Venues v ON m.venue_id = v.venue_id
        WHERE m.status = 'Scheduled'
        ORDER BY m.match_date LIMIT 4
    """)
    recent_matches = query("""
        SELECT m.match_id, t1.team_name AS team1, t2.team_name AS team2, v.venue_name, m.match_date, tw.team_name AS winner, m.result_margin
        FROM Matches m
        JOIN Teams t1 ON m.team1_id = t1.team_id
        JOIN Teams t2 ON m.team2_id = t2.team_id
        JOIN Venues v ON m.venue_id = v.venue_id
        LEFT JOIN Teams tw ON m.winner_id = tw.team_id
        WHERE m.status = 'Completed'
        ORDER BY m.match_id DESC LIMIT 3
    """)
    total_matches = query("SELECT COUNT(*) as cnt FROM Matches WHERE status='Completed'", fetchone=True)
    total_teams   = query("SELECT COUNT(*) as cnt FROM Teams", fetchone=True)
    total_players = query("SELECT COUNT(*) as cnt FROM Players", fetchone=True)
    top_batsman   = query("SELECT * FROM vw_TopBatsmen LIMIT 1", fetchone=True)
    top_bowler    = query("SELECT * FROM vw_TopBowlers LIMIT 1", fetchone=True)
    return render_template('index.html',
        ongoing_matches=ongoing_matches,
        upcoming_matches=upcoming_matches,
        recent_matches=recent_matches,
        total_matches=total_matches['cnt'] if total_matches else 0,
        total_teams=total_teams['cnt'] if total_teams else 0,
        total_players=total_players['cnt'] if total_players else 0,
        top_batsman=top_batsman,
        top_bowler=top_bowler
    )


@app.route('/matches')
@login_required
def matches():
    rows = query("""
        SELECT m.match_id, t1.team_name AS team1, t2.team_name AS team2,
               v.venue_name, m.match_date, m.match_type,
               tw.team_name AS winner, m.result_margin, m.status
        FROM Matches m
        JOIN Teams t1  ON m.team1_id  = t1.team_id
        JOIN Teams t2  ON m.team2_id  = t2.team_id
        JOIN Venues v  ON m.venue_id  = v.venue_id
        LEFT JOIN Teams tw ON m.winner_id = tw.team_id
        ORDER BY m.match_date DESC
    """)
    return render_template('matches.html', matches=rows)


@app.route('/players')
@login_required
def players():
    rows = query("""
        SELECT p.player_id, p.full_name, p.role, p.jersey_no, p.is_captain,
               t.team_name
        FROM Players p
        JOIN Teams t ON p.team_id = t.team_id
        ORDER BY t.team_name, p.full_name
    """)
    return render_template('players.html', players=rows)


@app.route('/players/add', methods=['GET', 'POST'])
@admin_required
def add_player():
    teams = query("SELECT team_id, team_name FROM Teams ORDER BY team_name")
    if request.method == 'POST':
        ok, err = execute(
            "INSERT INTO Players (team_id, full_name, role, jersey_no, is_captain) VALUES (%s,%s,%s,%s,%s)",
            (request.form['team_id'], request.form['full_name'],
             request.form['role'], request.form['jersey_no'],
             1 if request.form.get('is_captain') else 0)
        )
        if ok:
            flash('Player added successfully!', 'success')
            return redirect(url_for('players'))
        else:
            flash(f'Error: {err}', 'error')
    return render_template('add_player.html', teams=teams)


@app.route('/stats')
@login_required
def stats():
    batsmen = query("SELECT * FROM vw_TopBatsmen LIMIT 10")
    bowlers = query("SELECT * FROM vw_TopBowlers LIMIT 10")
    centuries = query("""
        SELECT p.full_name, t.team_name, bs.runs_scored, bs.balls_faced,
               bs.strike_rate, bs.match_id
        FROM BattingScorecard bs
        JOIN Players p ON bs.player_id = p.player_id
        JOIN Teams t ON p.team_id = t.team_id
        WHERE bs.runs_scored >= 100
        ORDER BY bs.runs_scored DESC
    """)
    fifers = query("""
        SELECT p.full_name, t.team_name, bw.wickets, bw.runs_given,
               bw.economy, bw.match_id
        FROM BowlingScorecard bw
        JOIN Players p ON bw.player_id = p.player_id
        JOIN Teams t ON p.team_id = t.team_id
        WHERE bw.wickets >= 5
        ORDER BY bw.wickets DESC
    """)
    return render_template('stats.html',
        batsmen=batsmen, bowlers=bowlers,
        centuries=centuries, fifers=fifers
    )


@app.route('/teams')
@login_required
def teams():
    rows = query("""
        SELECT t.team_id, t.team_name, t.city, t.coach, t.founded_yr,
               COUNT(p.player_id) AS player_count
        FROM Teams t
        LEFT JOIN Players p ON t.team_id = p.team_id
        GROUP BY t.team_id
        ORDER BY t.team_name
    """)
    return render_template('teams.html', teams=rows)

@app.route('/teams/<int:team_id>/players')
@login_required
def team_squad(team_id):
    team = query("SELECT * FROM Teams WHERE team_id=%s", (team_id,), fetchone=True)
    if not team:
        return "Team not found", 404
        
    players = query("""
        SELECT player_id, full_name, role, jersey_no, is_captain
        FROM Players
        WHERE team_id=%s
        ORDER BY is_captain DESC, role, full_name
    """, (team_id,))
    
    return render_template('team_squad.html', team=team, players=players)


@app.route('/teams/add', methods=['GET', 'POST'])
@admin_required
def add_team():
    if request.method == 'POST':
        ok, err = execute(
            "INSERT INTO Teams (team_name, city, coach, founded_yr) VALUES (%s,%s,%s,%s)",
            (request.form['team_name'], request.form['city'],
             request.form['coach'], request.form['founded_yr'])
        )
        if ok:
            # Init points table entry
            team_id = query("SELECT team_id FROM Teams WHERE team_name=%s",
                            (request.form['team_name'],), fetchone=True)
            if team_id:
                execute("INSERT IGNORE INTO PointsTable (team_id) VALUES (%s)",
                        (team_id['team_id'],))
            flash('Team added successfully!', 'success')
            return redirect(url_for('teams'))
        else:
            flash(f'Error: {err}', 'error')
    return render_template('add_team.html')

@app.route('/scorecard/<int:match_id>')
@login_required
def scorecard(match_id):
    # Match details from MySQL
    match = query("""
        SELECT m.match_id, t1.team_name AS team1, t2.team_name AS team2,
               v.venue_name, m.match_date, m.match_type,
               tw.team_name AS winner, m.result_margin, m.status,
               m.team1_id, m.team2_id
        FROM Matches m
        JOIN Teams t1 ON m.team1_id = t1.team_id
        JOIN Teams t2 ON m.team2_id = t2.team_id
        JOIN Venues v ON m.venue_id = v.venue_id
        LEFT JOIN Teams tw ON m.winner_id = tw.team_id
        WHERE m.match_id = %s
    """, (match_id,), fetchone=True)

    if not match:
        return "Match not found", 404

    # Batting scorecard — team1
    batting_team1 = query("""
        SELECT p.full_name, bs.runs_scored, bs.balls_faced,
               bs.fours, bs.sixes, bs.strike_rate, bs.dismissal_type
        FROM BattingScorecard bs
        JOIN Players p ON bs.player_id = p.player_id
        WHERE bs.match_id = %s AND bs.team_id = %s
        ORDER BY bs.runs_scored DESC
    """, (match_id, match['team1_id']))

    # Batting scorecard — team2
    batting_team2 = query("""
        SELECT p.full_name, bs.runs_scored, bs.balls_faced,
               bs.fours, bs.sixes, bs.strike_rate, bs.dismissal_type
        FROM BattingScorecard bs
        JOIN Players p ON bs.player_id = p.player_id
        WHERE bs.match_id = %s AND bs.team_id = %s
        ORDER BY bs.runs_scored DESC
    """, (match_id, match['team2_id']))

    # Bowling scorecard — team1
    bowling_team1 = query("""
        SELECT p.full_name, bw.overs_bowled, bw.runs_given,
               bw.wickets, bw.maidens, bw.economy
        FROM BowlingScorecard bw
        JOIN Players p ON bw.player_id = p.player_id
        WHERE bw.match_id = %s AND bw.team_id = %s
        ORDER BY bw.wickets DESC
    """, (match_id, match['team1_id']))

    # Bowling scorecard — team2
    bowling_team2 = query("""
        SELECT p.full_name, bw.overs_bowled, bw.runs_given,
               bw.wickets, bw.maidens, bw.economy
        FROM BowlingScorecard bw
        JOIN Players p ON bw.player_id = p.player_id
        WHERE bw.match_id = %s AND bw.team_id = %s
        ORDER BY bw.wickets DESC
    """, (match_id, match['team2_id']))

    # Totals
    team1_total = sum(p['runs_scored'] for p in batting_team1)
    team1_wickets = len(batting_team1)

    team2_total = sum(p['runs_scored'] for p in batting_team2)
    team2_wickets = len(batting_team2)

    # MongoDB commentary
    commentary_by_over = {}
    try:
        from pymongo import MongoClient
        mongo_client = MongoClient("mongodb://localhost:27017/")
        commentary_col = mongo_client["cricket_logs"]["commentary"]

        balls = list(commentary_col.find(
            {"match_id": match_id, "innings": 1},
            {"_id": 0}
        ).sort([("over", 1), ("ball", 1)]))

        for ball in balls:
            ov = ball['over']
            if ov not in commentary_by_over:
                commentary_by_over[ov] = []
            commentary_by_over[ov].append(ball)

        mongo_client.close()

    except Exception as e:
        print(f"MongoDB error: {e}")

    return render_template(
        'scorecard.html',
        match=match,
        batting_team1=batting_team1,
        batting_team2=batting_team2,
        bowling_team1=bowling_team1,
        bowling_team2=bowling_team2,
        commentary_by_over=commentary_by_over,
        team1_total=team1_total,
        team1_wickets=team1_wickets,
        team2_total=team2_total,
        team2_wickets=team2_wickets
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)
