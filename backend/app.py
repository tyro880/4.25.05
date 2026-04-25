from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import random
import string
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'shared-bike-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shared_bike.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app, supports_credentials=True)
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String(11), unique=True, nullable=False)
    nickname = db.Column(db.String(50), default='用户')
    password = db.Column(db.String(100), nullable=False)
    balance = db.Column(db.Float, default=0.0)
    ride_count = db.Column(db.Integer, default=0)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Bike(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bike_code = db.Column(db.String(6), unique=True, nullable=False)
    status = db.Column(db.String(20), default='available')
    battery = db.Column(db.Integer, default=100)
    lat = db.Column(db.Float, nullable=False)
    lng = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_no = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bike_id = db.Column(db.Integer, db.ForeignKey('bike.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime)
    duration = db.Column(db.Integer, default=0)
    cost = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='active')
    user = db.relationship('User', backref=db.backref('orders', lazy=True))
    bike = db.relationship('Bike', backref=db.backref('orders', lazy=True))


class RepairTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bike_id = db.Column(db.Integer, db.ForeignKey('bike.id'), nullable=False)
    fault_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(500), default='')
    status = db.Column(db.String(20), default='pending')
    remark = db.Column(db.String(500), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    user = db.relationship('User', backref=db.backref('repair_tickets', lazy=True))
    bike = db.relationship('Bike', backref=db.backref('repair_tickets', lazy=True))


def generate_bike_code():
    return ''.join(random.choices(string.digits, k=6))


def get_local_now():
    return datetime.now()

def generate_order_no():
    timestamp = get_local_now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.digits, k=4))
    return f'ORD{timestamp}{random_str}'


def init_db():
    db.create_all()
    
    if not User.query.filter_by(phone='13800138000').first():
        admin = User(
            phone='13800138000',
            nickname='管理员',
            password='admin123',
            balance=1000.0,
            is_admin=True
        )
        db.session.add(admin)
    
    if not User.query.filter_by(phone='13800138001').first():
        user = User(
            phone='13800138001',
            nickname='测试用户',
            password='123456',
            balance=100.0,
            is_admin=False
        )
        db.session.add(user)
    
    if Bike.query.count() == 0:
        base_lat = 39.9042
        base_lng = 116.4074
        
        for i in range(20):
            bike = Bike(
                bike_code=generate_bike_code(),
                status='available',
                battery=random.randint(50, 100),
                lat=base_lat + random.uniform(-0.02, 0.02),
                lng=base_lng + random.uniform(-0.03, 0.03)
            )
            db.session.add(bike)
    
    db.session.commit()


@app.route('/api/user/register', methods=['POST'])
def register():
    data = request.get_json()
    phone = data.get('phone')
    password = data.get('password')
    nickname = data.get('nickname', '用户')
    
    if not phone or not password:
        return jsonify({'success': False, 'message': '手机号和密码不能为空'})
    
    if User.query.filter_by(phone=phone).first():
        return jsonify({'success': False, 'message': '手机号已注册'})
    
    user = User(
        phone=phone,
        nickname=nickname,
        password=password,
        balance=0.0
    )
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '注册成功'})


@app.route('/api/user/login', methods=['POST'])
def login():
    data = request.get_json()
    phone = data.get('phone')
    password = data.get('password')
    
    user = User.query.filter_by(phone=phone).first()
    
    if not user or user.password != password:
        return jsonify({'success': False, 'message': '手机号或密码错误'})
    
    session['user_id'] = user.id
    
    return jsonify({
        'success': True,
        'message': '登录成功',
        'data': {
            'id': user.id,
            'phone': user.phone,
            'nickname': user.nickname,
            'balance': user.balance,
            'is_admin': user.is_admin
        }
    })


@app.route('/api/user/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'success': True, 'message': '已退出登录'})


@app.route('/api/user/info', methods=['GET'])
def get_user_info():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'})
    
    return jsonify({
        'success': True,
        'data': {
            'id': user.id,
            'phone': user.phone,
            'nickname': user.nickname,
            'balance': user.balance,
            'is_admin': user.is_admin,
            'ride_count': user.ride_count
        }
    })


@app.route('/api/user/recharge', methods=['POST'])
def recharge():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    data = request.get_json()
    amount = data.get('amount', 0)
    
    if amount <= 0:
        return jsonify({'success': False, 'message': '充值金额必须大于0'})
    
    user = User.query.get(user_id)
    user.balance += amount
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '充值成功',
        'data': {'balance': user.balance}
    })


@app.route('/api/bikes', methods=['GET'])
def get_bikes():
    bikes = Bike.query.filter_by(status='available').all()
    
    result = []
    for bike in bikes:
        result.append({
            'id': bike.id,
            'bike_code': bike.bike_code,
            'status': bike.status,
            'battery': bike.battery,
            'lat': bike.lat,
            'lng': bike.lng
        })
    
    return jsonify({'success': True, 'data': result})


@app.route('/api/bikes/<bike_code>', methods=['GET'])
def get_bike_info(bike_code):
    bike = Bike.query.filter_by(bike_code=bike_code).first()
    
    if not bike:
        return jsonify({'success': False, 'message': '车辆不存在'})
    
    return jsonify({
        'success': True,
        'data': {
            'id': bike.id,
            'bike_code': bike.bike_code,
            'status': bike.status,
            'battery': bike.battery,
            'lat': bike.lat,
            'lng': bike.lng
        }
    })


@app.route('/api/ride/start', methods=['POST'])
def start_ride():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    data = request.get_json()
    bike_code = data.get('bike_code')
    
    if not bike_code:
        return jsonify({'success': False, 'message': '请输入车辆编号'})
    
    user = User.query.get(user_id)
    bike = Bike.query.filter_by(bike_code=bike_code).first()
    
    if not bike:
        return jsonify({'success': False, 'message': '车辆不存在'})
    
    if bike.status != 'available':
        return jsonify({'success': False, 'message': '车辆不可用'})
    
    if user.balance < 1:
        return jsonify({'success': False, 'message': '余额不足，请先充值'})
    
    active_order = Order.query.filter_by(user_id=user_id, status='active').first()
    if active_order:
        return jsonify({'success': False, 'message': '您有未完成的行程'})
    
    bike.status = 'in_use'
    
    order = Order(
        order_no=generate_order_no(),
        user_id=user_id,
        bike_id=bike.id,
        start_time=get_local_now(),
        status='active'
    )
    
    db.session.add(order)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '开锁成功',
        'data': {
            'order_no': order.order_no,
            'start_time': order.start_time.isoformat(),
            'bike_code': bike.bike_code
        }
    })


@app.route('/api/ride/current', methods=['GET'])
def get_current_ride():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    order = Order.query.filter_by(user_id=user_id, status='active').first()
    
    if not order:
        return jsonify({'success': True, 'data': None})
    
    bike = Bike.query.get(order.bike_id)
    now = get_local_now()
    duration = int((now - order.start_time).total_seconds() / 60)
    
    intervals = (duration + 29) // 30
    cost = intervals * 1.0
    
    return jsonify({
        'success': True,
        'data': {
            'order_no': order.order_no,
            'bike_code': bike.bike_code,
            'start_time': order.start_time.isoformat(),
            'duration': duration,
            'current_cost': cost
        }
    })


@app.route('/api/ride/end', methods=['POST'])
def end_ride():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    order = Order.query.filter_by(user_id=user_id, status='active').first()
    
    if not order:
        return jsonify({'success': False, 'message': '没有进行中的行程'})
    
    bike = Bike.query.get(order.bike_id)
    user = User.query.get(user_id)
    
    now = get_local_now()
    duration = int((now - order.start_time).total_seconds() / 60)
    if duration < 1:
        duration = 1
    
    intervals = (duration + 29) // 30
    cost = intervals * 1.0
    
    if user.balance < cost:
        return jsonify({'success': False, 'message': '余额不足，请先充值'})
    
    user.balance -= cost
    user.ride_count += 1
    
    bike.status = 'available'
    bike.battery = max(0, bike.battery - 1)
    
    order.end_time = now
    order.duration = duration
    order.cost = cost
    order.status = 'completed'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '行程已结束',
        'data': {
            'order_no': order.order_no,
            'duration': duration,
            'cost': cost,
            'balance': user.balance
        }
    })


@app.route('/api/ride/report', methods=['POST'])
def report_fault():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    data = request.get_json()
    bike_code = data.get('bike_code')
    reason = data.get('reason', '')
    end_ride = data.get('end_ride', False)
    fault_type = data.get('fault_type', 'other')
    
    if not bike_code:
        return jsonify({'success': False, 'message': '请提供车辆编号'})
    
    bike = Bike.query.filter_by(bike_code=bike_code).first()
    if not bike:
        return jsonify({'success': False, 'message': '车辆不存在'})
    
    bike.status = 'fault'
    
    ticket = RepairTicket(
        user_id=user_id,
        bike_id=bike.id,
        fault_type=fault_type,
        description=reason,
        status='pending'
    )
    
    db.session.add(ticket)
    db.session.commit()
    
    if end_ride:
        order = Order.query.filter_by(user_id=user_id, status='active').first()
        if order and order.bike_id == bike.id:
            user = User.query.get(user_id)
            now = get_local_now()
            duration = int((now - order.start_time).total_seconds() / 60)
            if duration < 1:
                duration = 1
            
            intervals = (duration + 29) // 30
            cost = intervals * 1.0
            
            if user.balance >= cost:
                user.balance -= cost
                user.ride_count += 1
                
                order.end_time = now
                order.duration = duration
                order.cost = cost
                order.status = 'completed'
                
                db.session.commit()
                
                return jsonify({
                    'success': True,
                    'message': '已提交报修，管理员将尽快处理，行程已结束',
                    'data': {
                        'bike_code': bike_code,
                        'order_ended': True,
                        'cost': cost,
                        'balance': user.balance
                    }
                })
    
    return jsonify({
        'success': True,
        'message': '已提交报修，管理员将尽快处理',
        'data': {
            'bike_code': bike_code,
            'order_ended': False
        }
    })


@app.route('/api/user/orders', methods=['GET'])
def get_user_orders():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    orders = Order.query.filter_by(user_id=user_id).order_by(Order.start_time.desc()).all()
    
    result = []
    for order in orders:
        bike = Bike.query.get(order.bike_id)
        result.append({
            'order_no': order.order_no,
            'bike_code': bike.bike_code,
            'start_time': order.start_time.isoformat(),
            'end_time': order.end_time.isoformat() if order.end_time else None,
            'duration': order.duration,
            'cost': order.cost,
            'status': order.status
        })
    
    return jsonify({'success': True, 'data': result})


@app.route('/api/admin/bikes', methods=['GET'])
def admin_get_bikes():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user.is_admin:
        return jsonify({'success': False, 'message': '无权限'})
    
    bikes = Bike.query.order_by(Bike.created_at.desc()).all()
    
    result = []
    for bike in bikes:
        result.append({
            'id': bike.id,
            'bike_code': bike.bike_code,
            'status': bike.status,
            'battery': bike.battery,
            'lat': bike.lat,
            'lng': bike.lng,
            'created_at': bike.created_at.isoformat()
        })
    
    return jsonify({'success': True, 'data': result})


@app.route('/api/admin/bikes', methods=['POST'])
def admin_add_bike():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user.is_admin:
        return jsonify({'success': False, 'message': '无权限'})
    
    data = request.get_json()
    lat = data.get('lat', 39.9042 + random.uniform(-0.02, 0.02))
    lng = data.get('lng', 116.4074 + random.uniform(-0.03, 0.03))
    
    bike = Bike(
        bike_code=generate_bike_code(),
        status='available',
        battery=100,
        lat=lat,
        lng=lng
    )
    
    db.session.add(bike)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '添加成功',
        'data': {
            'id': bike.id,
            'bike_code': bike.bike_code
        }
    })


@app.route('/api/admin/bikes/<int:bike_id>/fault', methods=['POST'])
def admin_mark_fault(bike_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user.is_admin:
        return jsonify({'success': False, 'message': '无权限'})
    
    bike = Bike.query.get(bike_id)
    if not bike:
        return jsonify({'success': False, 'message': '车辆不存在'})
    
    if bike.status == 'in_use':
        return jsonify({'success': False, 'message': '车辆正在使用中'})
    
    bike.status = 'fault'
    
    data = request.get_json()
    fault_type = data.get('fault_type', 'other')
    description = data.get('description', '管理员标记故障')
    
    ticket = RepairTicket(
        user_id=user_id,
        bike_id=bike.id,
        fault_type=fault_type,
        description=description,
        status='pending'
    )
    
    db.session.add(ticket)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '已标记为故障车并创建报修工单'})


@app.route('/api/admin/bikes/<int:bike_id>/repair', methods=['POST'])
def admin_repair_bike(bike_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user.is_admin:
        return jsonify({'success': False, 'message': '无权限'})
    
    bike = Bike.query.get(bike_id)
    if not bike:
        return jsonify({'success': False, 'message': '车辆不存在'})
    
    bike.status = 'available'
    bike.battery = 100
    db.session.commit()
    
    return jsonify({'success': True, 'message': '车辆已修复'})


@app.route('/api/admin/orders', methods=['GET'])
def admin_get_orders():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user.is_admin:
        return jsonify({'success': False, 'message': '无权限'})
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Order.query
    
    if start_date:
        start = datetime.fromisoformat(start_date)
        query = query.filter(Order.start_time >= start)
    if end_date:
        end = datetime.fromisoformat(end_date) + timedelta(days=1)
        query = query.filter(Order.start_time < end)
    
    orders = query.order_by(Order.start_time.desc()).all()
    
    result = []
    for order in orders:
        user_obj = User.query.get(order.user_id)
        bike = Bike.query.get(order.bike_id)
        result.append({
            'order_no': order.order_no,
            'user_phone': user_obj.phone if user_obj else '',
            'bike_code': bike.bike_code,
            'start_time': order.start_time.isoformat(),
            'end_time': order.end_time.isoformat() if order.end_time else None,
            'duration': order.duration,
            'cost': order.cost,
            'status': order.status
        })
    
    today = get_local_now().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = today_start + timedelta(days=1)
    
    today_orders = Order.query.filter(
        Order.end_time >= today_start,
        Order.end_time < today_end,
        Order.status == 'completed'
    ).all()
    today_income = sum(order.cost for order in today_orders)
    
    return jsonify({
        'success': True,
        'data': {
            'orders': result,
            'today_income': today_income
        }
    })


@app.route('/api/admin/users', methods=['GET'])
def admin_get_users():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user.is_admin:
        return jsonify({'success': False, 'message': '无权限'})
    
    users = User.query.order_by(User.created_at.desc()).all()
    
    result = []
    for u in users:
        result.append({
            'id': u.id,
            'phone': u.phone,
            'nickname': u.nickname,
            'balance': u.balance,
            'ride_count': u.ride_count,
            'is_admin': u.is_admin,
            'created_at': u.created_at.isoformat()
        })
    
    return jsonify({'success': True, 'data': result})


@app.route('/api/admin/repair-tickets', methods=['GET'])
def admin_get_repair_tickets():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user.is_admin:
        return jsonify({'success': False, 'message': '无权限'})
    
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    
    if page < 1:
        page = 1
    if limit < 1:
        limit = 10
    
    query = RepairTicket.query
    
    if status:
        query = query.filter(RepairTicket.status == status)
    
    total = query.count()
    
    tickets = query.order_by(RepairTicket.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    
    result = []
    for ticket in tickets:
        user_obj = User.query.get(ticket.user_id)
        bike = Bike.query.get(ticket.bike_id)
        result.append({
            'id': ticket.id,
            'user_id': ticket.user_id,
            'user_phone': user_obj.phone if user_obj else '',
            'bike_id': ticket.bike_id,
            'bike_code': bike.bike_code if bike else '',
            'fault_type': ticket.fault_type,
            'description': ticket.description,
            'status': ticket.status,
            'remark': ticket.remark,
            'created_at': ticket.created_at.isoformat() if ticket.created_at else None,
            'resolved_at': ticket.resolved_at.isoformat() if ticket.resolved_at else None
        })
    
    return jsonify({
        'success': True,
        'data': {
            'list': result,
            'total': total,
            'page': page,
            'limit': limit
        }
    })


@app.route('/api/admin/repair-tickets/<int:ticket_id>/resolve', methods=['POST'])
def admin_resolve_ticket(ticket_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录', 'code': 401})
    
    user = User.query.get(user_id)
    if not user.is_admin:
        return jsonify({'success': False, 'message': '无权限'})
    
    try:
        ticket = RepairTicket.query.get(ticket_id)
        if not ticket:
            return jsonify({'success': False, 'message': '工单不存在'})
        
        if ticket.status == 'resolved':
            return jsonify({'success': False, 'message': '工单已处理'})
        
        data = request.get_json()
        remark = data.get('remark', '')
        
        ticket.status = 'resolved'
        ticket.remark = remark
        ticket.resolved_at = get_local_now()
        
        bike = Bike.query.get(ticket.bike_id)
        if bike:
            active_order = Order.query.filter_by(
                bike_id=bike.id,
                status='active'
            ).first()
            
            if active_order:
                db.session.commit()
                return jsonify({
                    'success': True,
                    'message': '工单已处理，车辆正在使用中，请等待用户结束行程'
                })
            
            bike.status = 'available'
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': '工单已处理，车辆已恢复可用'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'处理失败：{str(e)}'})


if __name__ == '__main__':
    with app.app_context():
        init_db()
        print('数据库初始化完成')
    
    print('共享自行车管理系统后端启动中...')
    print('访问 http://localhost:5000')
    app.run(debug=True, host='0.0.0.0', port=5000)
