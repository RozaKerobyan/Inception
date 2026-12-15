"""
Admin panel — run separately on port 5001:
    python admin_app.py
Shares the same chat.db as app.py.
"""
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

app = Flask(__name__, template_folder='templates/admin')
with open(os.environ['SECRET_KEY_FILE'], encoding='utf-8') as secret_file:
    app.secret_key = secret_file.read().rstrip('\n')

DB_PATH = os.environ.get(
    'CHAT_DB_PATH',
    os.path.join(os.path.dirname(__file__), 'chat.db')
)

with open(os.environ['ADMIN_PASSWORD_FILE'], encoding='utf-8') as secret_file:
    ADMIN_PASSWORD = secret_file.read().rstrip('\n')

SITE_DATA = {'name': 'Roza Kerobyan'}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def get_conversations():
    conn = get_db()
    rows = conn.execute(
        '''SELECT c.*,
                  (SELECT content FROM messages m
                   WHERE m.conversation_id = c.id
                   ORDER BY m.created_at DESC LIMIT 1) AS latest_message
           FROM conversations c ORDER BY updated_at DESC'''
    ).fetchall()
    conn.close()
    return rows


def get_conversation(cid):
    conn = get_db()
    row = conn.execute('SELECT * FROM conversations WHERE id = ?', (cid,)).fetchone()
    conn.close()
    return row


def get_messages(cid):
    conn = get_db()
    rows = conn.execute(
        'SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC', (cid,)
    ).fetchall()
    conn.close()
    return rows


def add_message(conversation_id, sender, content):
    conn = get_db()
    conn.execute(
        'INSERT INTO messages (conversation_id, sender, content) VALUES (?, ?, ?)',
        (conversation_id, sender, content)
    )
    conn.execute(
        'UPDATE conversations SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
        ('answered' if sender == 'admin' else 'waiting', conversation_id)
    )
    conn.commit()
    conn.close()

    # notify main app server so Socket.IO clients get the update
    try:
        import json, urllib.request
        payload = json.dumps({'conversation_id': conversation_id, 'sender': sender, 'content': content}).encode('utf-8')
        notify_url = os.environ.get(
            'NOTIFY_URL',
            'http://127.0.0.1:5000/notify'
        )

        req = urllib.request.Request(notify_url, data=payload, headers={
            'Content-Type': 'application/json'
        })
        urllib.request.urlopen(req, timeout=1)
    except Exception:
        pass


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated


@app.route('/')
@admin_required
def admin_dashboard():
    conversations = get_conversations()
    unread = sum(1 for c in conversations if c['status'] in ('new', 'waiting'))
    return render_template('dashboard.html', data=SITE_DATA, conversations=conversations, unread=unread)


@app.route('/conversation/<int:conversation_id>', methods=['GET', 'POST'])
@admin_required
def admin_conversation(conversation_id):
    conversation = get_conversation(conversation_id)
    if not conversation:
        flash('Conversation not found.', 'error')
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        reply = request.form.get('reply', '').strip()
        if reply:
            add_message(conversation_id, 'admin', reply)
            flash('Reply sent.', 'success')
        return redirect(url_for('admin_conversation', conversation_id=conversation_id))

    messages = get_messages(conversation_id)
    return render_template('conversation.html', data=SITE_DATA, conversation=conversation, messages=messages)


@app.route('/conversation/<int:conversation_id>/history')
@admin_required
def admin_history(conversation_id):
    messages = get_messages(conversation_id)
    return jsonify([
        {'sender': m['sender'], 'content': m['content'], 'created_at': m['created_at']}
        for m in messages
    ])


@app.route('/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('password', '') == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Wrong password.', 'error')
    return render_template('login.html', data=SITE_DATA)


@app.route('/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))


if __name__ == '__main__':
    app.run(debug=True, port=5001)
