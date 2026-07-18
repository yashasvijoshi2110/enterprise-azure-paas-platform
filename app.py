import os
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "support_portal.db"

app = Flask(
    __name__,
    template_folder="app/templates",
    static_folder="app/static"
)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{DATABASE_PATH.as_posix()}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Ticket(db.Model):
    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)
    incident_number = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )
    title = db.Column(db.String(200), nullable=False)
    service = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    priority = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(
        db.String(30),
        nullable=False,
        default="Open"
    )
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/tickets/create", methods=["GET", "POST"])
def create_ticket():
    if request.method == "POST":
        ticket = Ticket(
            incident_number="TEMP",
            title=request.form.get("title", "").strip(),
            service=request.form.get("service", "").strip(),
            category=request.form.get("category", "").strip(),
            priority=request.form.get("priority", "").strip(),
            description=request.form.get("description", "").strip()
        )

        db.session.add(ticket)
        db.session.flush()

        ticket.incident_number = f"INC-{ticket.id:05d}"

        db.session.commit()

        return jsonify(
            {
                "message": "Support ticket submitted successfully",
                "incident_number": ticket.incident_number,
                "status": ticket.status
            }
        ), 201

    return render_template("create_ticket.html")

@app.route("/tickets")
def list_tickets():
    tickets = Ticket.query.order_by(Ticket.created_at.desc()).all()
    return render_template("tickets.html", tickets=tickets)

@app.route("/tickets/<int:ticket_id>", methods=["GET", "POST"])
def ticket_detail(ticket_id):
    ticket = db.get_or_404(Ticket, ticket_id)

    if request.method == "POST":
        allowed_statuses = {
            "Open",
            "In Progress",
            "Pending Customer",
            "Resolved"
        }

        new_status = request.form.get("status", "").strip()

        if new_status not in allowed_statuses:
            return jsonify({"error": "Invalid ticket status"}), 400

        ticket.status = new_status
        db.session.commit()

        return redirect(
            url_for("ticket_detail", ticket_id=ticket.id)
        )

    return render_template(
        "ticket_detail.html",
        ticket=ticket
    )

@app.route("/health")
def health():
    return jsonify(
        {
            "application": "enterprise-cloud-support-portal",
            "status": "healthy",
            "environment": os.getenv("ENVIRONMENT", "local")
        }
    ), 200


if __name__ == "__main__":
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with app.app_context():
        db.create_all()

    app.run(host="0.0.0.0", port=5000, debug=True)