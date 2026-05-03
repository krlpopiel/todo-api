import json
import boto3
import uuid
from datetime import datetime

# Klient DynamoDB — boto3 automatycznie korzysta z roli IAM przypisanej do Lambdy
dynamodb = boto3.resource('dynamodb')
TABLE_NAME = 'TodoItems'          # musi się zgadzać z nazwą tabeli w DynamoDB
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    """
    Główna funkcja wywoływana przez AWS Lambda.
    Obsługuje HTTP methods: GET, POST, DELETE.
    """
    method = event.get('httpMethod', 'GET')
    path   = event.get('path', '/')

    # Routing po metodzie HTTP
    if method == 'GET' and path == '/todos':
        return get_all_todos()

    elif method == 'POST' and path == '/todos':
        body = json.loads(event.get('body') or '{}')
        return create_todo(body)

    elif method == 'DELETE' and path.startswith('/todos/'):
        todo_id = path.split('/')[-1]
        return delete_todo(todo_id)

    return response(404, {'error': 'Not found'})


# ─── Handlery operacji CRUD ────────────────────────────────────────────

def get_all_todos():
    """Pobiera wszystkie zadania z DynamoDB (scan).""",
    result = table.scan()
    items  = result.get('Items', [])
    return response(200, {'todos': items, 'count': len(items)})


def create_todo(body):
    """Tworzy nowe zadanie i zapisuje je w DynamoDB.""",
    title = body.get('title', '').strip()
    if not title:
        return response(400, {'error': 'Pole title jest wymagane'})

    item = {
        'id':         str(uuid.uuid4()),   # unikalny identyfikator
        'title':      title,
        'done':       False,
        'created_at': datetime.utcnow().isoformat(),
    }
    table.put_item(Item=item)
    return response(201, {'message': 'Zadanie utworzone', 'todo': item})


def delete_todo(todo_id):
    """Usuwa zadanie o podanym ID z DynamoDB.""",
    table.delete_item(Key={'id': todo_id})
    return response(200, {'message': f'Zadanie {todo_id} usunięte'})


# ─── Helper HTTP response ──────────────────────────────────────────────

def response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',   # CORS — dla frontendu
        },
        'body': json.dumps(body, ensure_ascii=False, default=str),
    }
