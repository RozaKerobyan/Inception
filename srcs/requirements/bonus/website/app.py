import os
import sqlite3
import time
import json
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, Response, stream_with_context
from flask_socketio import SocketIO, join_room, leave_room

app = Flask(__name__)
with open(os.environ['SECRET_KEY_FILE'], encoding='utf-8') as secret_file:
    app.secret_key = secret_file.read().rstrip('\n')

DB_PATH = os.environ.get(
    'CHAT_DB_PATH',
    os.path.join(os.path.dirname(__file__), 'chat.db')
)

# Socket.IO
socketio = SocketIO(app, cors_allowed_origins='*', async_mode='gevent')

@socketio.on('join')
def handle_join(data):
    try:
        cid = int(data.get('conversation_id'))
    except Exception:
        return
    join_room(f'conv_{cid}')


@socketio.on('leave')
def handle_leave(data):
    try:
        cid = int(data.get('conversation_id'))
    except Exception:
        return
    leave_room(f'conv_{cid}')

SITE_DATA = {
    'name': 'Roza Kerobyan',
    'title': 'Software Engineer',
    'subtitle': 'Building clean, reliable software with C, Python, and Flask.',
    'contact': {
        'email': 'rozakerobyan@gmail.com',
        'location': 'Yerevan, Armenia'
    },
    'profile': (
        'A quick learner with strong self-study habits and a passion for sharing knowledge. '
        'I enjoy solving problems, working in Linux environments, and building reliable software.'
    ),
    'experience': [
        {
            'role': 'Volunteer, 42 Yerevan',
            'period': 'Sep 2025 – Dec 2025',
            'overview': 'Encouraged student communication, supported peer-to-peer learning, and helped resolve technical issues.',
            'details': [
                'Facilitated knowledge sharing among learners in a collaborative environment.',
                'Assisted students with technical workflows and debugging problems.',
                'Helped strengthen communication and teamwork across projects.'
            ]
        }
    ],
    'education': [
        {
            'institution': '42 Yerevan',
            'period': '2025 – Present',
            'highlights': [
                'Developed strong skills in C and C++ programming.',
                'Learned algorithms, data structures, and object-oriented programming.',
                'Worked extensively in Unix/Linux environments with Git and CLI tooling.',
                'Built autonomy through project-based deadlines in a peer-driven model.'
            ]
        },
        {
            'institution': 'Tumo Labs',
            'period': '2024 – 2025',
            'highlights': [
                'Studied Python programming, algorithms, and data structures.',
                'Applied machine learning fundamentals to small projects.',
                'Gained experience with Python frameworks and analysis tools.'
            ]
        }
    ],
    'skills': [
        'Shell', 'Linux', 'C/C++', 'Python', 'Flask',
        'Git / GitHub', 'SQLite', 'Makefile', 'Telegram/Discord bots'
    ],
    'languages': [
        {'name': 'Armenian', 'level': 'C1'},
        {'name': 'English',  'level': 'B2'},
        {'name': 'Georgian', 'level': 'B1'},
        {'name': 'Russian',  'level': 'A2'}
    ],
    'projects': [
        {
            'title': 'cub3D',
            'subtitle': 'C · Ray-casting · MiniLibX',
            'description': (
                'A 3D maze game inspired by Wolfenstein 3D, built from scratch in C using the '
                'ray-casting technique. Renders a first-person perspective view of a 2D map in real time.'
            ),
            'highlights': [
                'Ray-casting engine written in pure C',
                'Textured walls rendered with MiniLibX',
                'Keyboard-controlled player movement and rotation',
                'Custom map parser with strict error handling'
            ],
            'github': 'https://github.com/RozaKerobyan/cub3D'
        },
        {
            'title': 'minitalk',
            'subtitle': 'C · UNIX Signals · IPC',
            'description': (
                'A client-server communication program using only UNIX signals (SIGUSR1 / SIGUSR2). '
                'The client encodes messages bit by bit and the server decodes and prints them.'
            ),
            'highlights': [
                'Inter-process communication via UNIX signals',
                'Bit-level message encoding and decoding',
                'Server handles multiple clients sequentially',
                'Acknowledgement signals for reliable delivery'
            ],
            'github': 'https://github.com/RozaKerobyan/minitalk'
        },
        {
            'title': 'so_long',
            'subtitle': 'C · 2D Game · MiniLibX',
            'description': (
                'A small 2D tile-based game in C with MiniLibX. '
                'The player navigates a map, collects items, and reaches the exit — '
                'rendered with XPM sprites and validated with BFS pathfinding.'
            ),
            'highlights': [
                '2D game loop with keyboard event handling',
                'Map validation and BFS pathfinding check',
                'Sprite rendering with MiniLibX',
                'Move counter displayed in the terminal'
            ],
            'github': 'https://github.com/RozaKerobyan/so_long'
        },
        {
            'title': 'Libft',
            'subtitle': 'C · Standard Library · 42 Core',
            'description': (
                'A custom re-implementation of the C standard library — the foundation of every '
                '42 project. Covers string manipulation, memory management, linked lists, and more.'
            ),
            'highlights': [
                'Re-implementation of libc functions (ft_strlen, ft_memcpy, ft_split…)',
                'Bonus linked-list functions (ft_lstnew, ft_lstadd_back…)',
                'Used as a dependency in all subsequent 42 projects',
                'Strict 42 Norm compliance throughout'
            ],
            'github': 'https://github.com/RozaKerobyan/Libft'
        }
    ]
}

# check for optional profile image in common static locations
possible_images = [
    os.path.join(os.path.dirname(__file__), 'static', 'images', 'my.jpg'),
    os.path.join(os.path.dirname(__file__), 'static', 'my.jpg'),
    os.path.join(os.path.dirname(__file__), 'my.jpg'),
    os.path.join(os.path.dirname(__file__), 'static', 'profile.jpg'),
]
SITE_DATA['profile_image'] = None
for path in possible_images:
    if os.path.exists(path):
        rel_path = os.path.relpath(path, os.path.join(os.path.dirname(__file__), 'static'))
        SITE_DATA['profile_image'] = rel_path.replace('\\', '/')
        break


# ── DB helpers ────────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            sender TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        );
    ''')
    conn.commit()
    conn.close()


def create_conversation(name, email, content):
    conn = get_db()
    cursor = conn.execute('INSERT INTO conversations (name, email) VALUES (?, ?)', (name, email))
    cid = cursor.lastrowid
    conn.execute(
        'INSERT INTO messages (conversation_id, sender, content) VALUES (?, ?, ?)',
        (cid, 'user', content)
    )
    conn.commit()
    conn.close()
    return cid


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
    # emit to any connected Socket.IO clients in the conversation room
    try:
        payload = {'sender': sender, 'content': content, 'conversation_id': conversation_id}
        socketio.emit('new_message', payload, room=f'conv_{conversation_id}')
    except Exception:
        pass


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


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html', data=SITE_DATA, conversation_id=session.get('conversation_id'))


@app.route('/chat', methods=['GET', 'POST'])
def chat():
    conversation_id = session.get('conversation_id')
    conversation = None
    messages = []

    if request.method == 'POST':
        name    = request.form.get('name', '').strip()
        email   = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

        if not name or not email or not message:
            if is_ajax:
                return jsonify({'success': False, 'error': 'Please fill in all fields.'}), 400
            flash('Please fill in all fields.', 'error')
            return redirect(url_for('chat'))

        if conversation_id:
            existing = get_conversation(conversation_id)
            if existing:
                add_message(conversation_id, 'user', message)
            else:
                session.pop('conversation_id', None)
                conversation_id = create_conversation(name, email, message)
                session['conversation_id'] = conversation_id
        else:
            conversation_id = create_conversation(name, email, message)
            session['conversation_id'] = conversation_id

        if is_ajax:
            messages = get_messages(conversation_id)
            return jsonify({
                'success': True,
                'conversation_id': conversation_id,
                'messages': [
                    {'sender': m['sender'], 'content': m['content'], 'created_at': m['created_at']}
                    for m in messages
                ]
            })
        return redirect(url_for('chat'))

    if conversation_id:
        conversation = get_conversation(conversation_id)
        if not conversation:
            session.pop('conversation_id', None)
        else:
            messages = get_messages(conversation_id)

    return render_template('chat.html', data=SITE_DATA, conversation=conversation, messages=messages)


@app.route('/chat/history/<int:conversation_id>')
def chat_history(conversation_id):
    messages = get_messages(conversation_id)
    return jsonify([
        {'sender': m['sender'], 'content': m['content'], 'created_at': m['created_at']}
        for m in messages
    ])


@app.route('/stream/<int:conversation_id>')
def stream(conversation_id):
    def event_stream(cid):
        last_id = 0
        msgs = get_messages(cid)
        if msgs:
            try:
                last_id = msgs[-1]['id']
            except Exception:
                last_id = 0

        while True:
            msgs = get_messages(cid)
            new_msgs = [m for m in msgs if m['id'] > last_id]
            for m in new_msgs:
                last_id = m['id']
                payload = {'sender': m['sender'], 'content': m['content'], 'created_at': m['created_at']}
                yield f"data: {json.dumps(payload)}\n\n"
            time.sleep(1)

    headers = {
        'Cache-Control': 'no-cache',
        'X-Accel-Buffering': 'no'
    }
    return Response(stream_with_context(event_stream(conversation_id)), mimetype='text/event-stream', headers=headers)


@app.route('/notify', methods=['POST'])
def notify():
    """Simple endpoint to notify this server about a new message (used by admin_app).
    Expects JSON: {conversation_id: int, sender: 'admin'|'user', content: str}
    """
    data = request.get_json() or {}
    try:
        cid = int(data.get('conversation_id'))
    except Exception:
        return jsonify({'success': False, 'error': 'invalid conversation_id'}), 400
    sender = data.get('sender', 'admin')
    content = data.get('content', '')
    if not content:
        return jsonify({'success': False, 'error': 'empty content'}), 400
    # do not duplicate DB insert here — admin_app already writes to DB; just emit
    payload = {'sender': sender, 'content': content, 'created_at': time.strftime('%Y-%m-%d %H:%M:%S')}
    socketio.emit('new_message', payload, room=f'conv_{cid}')
    return jsonify({'success': True})


if __name__ == '__main__':
    init_db()
    # run via SocketIO so realtime events work
    socketio.run(app, debug=True, port=5000)
