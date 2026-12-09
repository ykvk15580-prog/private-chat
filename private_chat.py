import os
from flask import Flask, render_template, request
from flask_socketio import SocketIO, join_room, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'private_chat_secret_99'
socketio = SocketIO(app, cors_allowed_origins="*")

active_rooms = {} 
user_rooms = {}

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('join')
def on_join(data):
    username = data['username']
    room = data['room']
    
    join_room(room)
    user_rooms[request.sid] = (room, username)
    
    if room not in active_rooms:
        active_rooms[room] = {'users': set(), 'messages': []}
    
    active_rooms[room]['users'].add(request.sid)
    
    for msg in active_rooms[room]['messages']:
        emit('receive_message', msg, to=request.sid)
        
    emit('status', {'msg': f'{username} ग्रुप में शामिल हुए।'}, room=room)

@socketio.on('send_message')
def handle_message(data):
    room = data['room']
    msg_data = {'username': data['username'], 'msg': data['msg']}
    
    if room in active_rooms:
        active_rooms[room]['messages'].append(msg_data)
        emit('receive_message', msg_data, room=room)

@socketio.on('disconnect')
def on_disconnect():
    if request.sid in user_rooms:
        room, username = user_rooms.pop(request.sid)
        if room in active_rooms:
            active_rooms[room]['users'].discard(request.sid)
            emit('status', {'msg': f'{username} ऑफलाइन हो गए।'}, room=room)
            
            if len(active_rooms[room]['users']) == 0:
                del active_rooms[room]

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host='0.0.0.0', port=port, allow_unsafe_werkzeug=True)
  
