
from aiohttp import web
from datetime import datetime
from uuid import uuid4
import hashlib
import re
import json
from functools import wraps

# Хранилища
users = {}
ads = {}
tokens = {}


class User:
    def __init__(self, email, password):
        self.id = str(uuid4())
        self.email = email
        self.password_hash = hashlib.sha256(password.encode()).hexdigest()
        self.created_at = datetime.now().isoformat()

    def check_password(self, password):
        return self.password_hash == hashlib.sha256(password.encode()).hexdigest()

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'created_at': self.created_at
        }


class Ad:
    def __init__(self, title, description, owner_id):
        self.id = str(uuid4())
        self.title = title
        self.description = description
        self.created_at = datetime.now().isoformat()
        self.owner_id = owner_id

    def to_dict(self):
        owner = users.get(self.owner_id)
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at,
            'owner': owner.to_dict() if owner else None
        }


def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def json_response(data, status=200):
    return web.json_response(data, status=status)


def error_response(message, status=400):
    return web.json_response({'error': message}, status=status)


# ============== USER HANDLERS ==============

async def register(request):
    try:
        data = await request.json()
    except:
        return error_response('Invalid JSON', 400)

    if not data or 'email' not in data or 'password' not in data:
        return error_response('Email and password required', 400)

    if not validate_email(data['email']):
        return error_response('Invalid email format', 400)

    if len(data['password']) < 6:
        return error_response('Password must be at least 6 characters', 400)

    # Проверка на существующего пользователя
    for user in users.values():
        if user.email == data['email']:
            return error_response('User already exists', 409)

    user = User(data['email'], data['password'])
    users[user.id] = user

    return json_response(user.to_dict(), 201)


async def login(request):
    try:
        data = await request.json()
    except:
        return error_response('Invalid JSON', 400)

    if not data or 'email' not in data or 'password' not in data:
        return error_response('Email and password required', 400)

    # Поиск пользователя по email
    user = None
    for u in users.values():
        if u.email == data['email']:
            user = u
            break

    if not user or not user.check_password(data['password']):
        return error_response('Invalid email or password', 401)

    # Создание токена
    token = hashlib.sha256(f"{user.id}{datetime.now().isoformat()}".encode()).hexdigest()
    tokens[token] = user.id

    return json_response({'token': token, 'user': user.to_dict()})


async def logout(request):
    token = request.headers.get('Authorization')
    if token and token in tokens:
        del tokens[token]
    return json_response({'message': 'Logged out successfully'})


# ============== AD HANDLERS ==============

async def list_ads(request):
    ads_list = [ad.to_dict() for ad in ads.values()]
    return json_response(ads_list)


async def create_ad(request):
    # Проверка авторизации
    token = request.headers.get('Authorization')
    if not token or token not in tokens:
        return error_response('Authorization required', 401)

    user_id = tokens[token]

    try:
        data = await request.json()
    except:
        return error_response('Invalid JSON', 400)

    if not data or 'title' not in data or 'description' not in data:
        return error_response('Missing required fields: title, description', 400)

    ad = Ad(data['title'], data['description'], user_id)
    ads[ad.id] = ad

    return json_response(ad.to_dict(), 201)


async def get_ad(request):
    ad_id = request.match_info.get('ad_id')
    ad = ads.get(ad_id)

    if not ad:
        return error_response('Ad not found', 404)

    return json_response(ad.to_dict())


async def update_ad(request):
    ad_id = request.match_info.get('ad_id')
    ad = ads.get(ad_id)

    if not ad:
        return error_response('Ad not found', 404)

    # Проверка авторизации
    token = request.headers.get('Authorization')
    if not token or token not in tokens:
        return error_response('Authorization required', 401)

    user_id = tokens[token]

    # Проверка прав владельца
    if ad.owner_id != user_id:
        return error_response('Permission denied. Only owner can modify this ad', 403)

    try:
        data = await request.json()
    except:
        return error_response('Invalid JSON', 400)

    if 'title' in data:
        ad.title = data['title']
    if 'description' in data:
        ad.description = data['description']

    return json_response(ad.to_dict())


async def delete_ad(request):
    ad_id = request.match_info.get('ad_id')
    ad = ads.get(ad_id)

    if not ad:
        return error_response('Ad not found', 404)

    # Проверка авторизации
    token = request.headers.get('Authorization')
    if not token or token not in tokens:
        return error_response('Authorization required', 401)

    user_id = tokens[token]

    # Проверка прав владельца
    if ad.owner_id != user_id:
        return error_response('Permission denied. Only owner can delete this ad', 403)

    del ads[ad_id]
    return json_response({'message': 'Ad deleted successfully'})


async def health_check(request):
    return json_response({'status': 'ok', 'timestamp': datetime.now().isoformat()})


# ============== ROUTES SETUP ==============

def setup_routes(app):
    # User routes
    app.router.add_post('/api/register', register)
    app.router.add_post('/api/login', login)
    app.router.add_post('/api/logout', logout)

    # Ad routes
    app.router.add_get('/api/ads', list_ads)
    app.router.add_get('/api/ad/{ad_id}', get_ad)
    app.router.add_post('/api/ad', create_ad)
    app.router.add_put('/api/ad/{ad_id}', update_ad)
    app.router.add_delete('/api/ad/{ad_id}', delete_ad)

    # Health check
    app.router.add_get('/api/health', health_check)


def create_app():
    app = web.Application()
    setup_routes(app)
    return app


if __name__ == '__main__':
    app = create_app()
    web.run_app(app, host='0.0.0.0', port=8080)