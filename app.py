from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# =====================
# Database config
# =====================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trades.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =====================
# Database Model
# =====================
class Trade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(20))
    symbol = db.Column(db.String(20))
    trade_type = db.Column(db.String(10))
    lot_size = db.Column(db.Float)
    pnl = db.Column(db.Float)
    strategy = db.Column(db.String(50))
    notes = db.Column(db.String(200))


# =====================
# Dashboard + Analytics
# =====================
@app.route('/')
def dashboard():
    trades = Trade.query.all()

    total_trades = len(trades)
    total_pnl = sum(t.pnl for t in trades) if trades else 0

    wins = len([t for t in trades if t.pnl > 0])
    losses = len([t for t in trades if t.pnl < 0])

    win_rate = round((wins / total_trades) * 100, 2) if total_trades > 0 else 0

    # Strategy-wise PnL
    strategy_pnl = {}
    for t in trades:
        if t.strategy:
            strategy_pnl[t.strategy] = strategy_pnl.get(t.strategy, 0) + t.pnl

    # Daily PnL
    daily_pnl = {}
    for t in trades:
        daily_pnl[t.date] = daily_pnl.get(t.date, 0) + t.pnl

    best_day = max(daily_pnl.items(), key=lambda x: x[1]) if daily_pnl else ("-", 0)
    worst_day = min(daily_pnl.items(), key=lambda x: x[1]) if daily_pnl else ("-", 0)

    return render_template(
        "dashboard.html",
        trades=trades,
        total_trades=total_trades,
        total_pnl=total_pnl,
        wins=wins,
        losses=losses,
        win_rate=win_rate,
        strategy_pnl=strategy_pnl,
        best_day=best_day,
        worst_day=worst_day
    )


# =====================
# Add Trade
# =====================
@app.route('/add', methods=['GET', 'POST'])
def add_trade():
    if request.method == 'POST':
        trade = Trade(
            date=request.form['date'],
            symbol=request.form['symbol'],
            trade_type=request.form['trade_type'],
            lot_size=float(request.form['lot_size']),
            pnl=float(request.form['pnl']),
            strategy=request.form['strategy'],
            notes=request.form['notes']
        )
        db.session.add(trade)
        db.session.commit()
        return redirect('/')
    return render_template("add_trade.html")


# =====================
# App Start
# =====================
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=8000, debug=True)

