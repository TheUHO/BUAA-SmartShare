"""
WebSocket consumers for real-time messaging
"""
import json
import asyncio
from channels.generic.websocket import AsyncWebsocketConsumer
from django.utils.timezone import now
from messages import db as message_db


class MessageConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time messaging
    """

    # 存储连接的用户：{user_id: set(channel_names)}
    connected_users = {}

    async def connect(self):
        """处理WebSocket连接"""
        user_id = self.scope['url_route']['kwargs'].get('user_id')
        if not user_id:
            await self.close()
            return

        user_id = int(user_id)
        self.user_id = user_id
        self.room_group_name = f'user_{user_id}'

        # 将当前连接加入用户组
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        # 记录用户连接
        if user_id not in self.connected_users:
            self.connected_users[user_id] = set()
        self.connected_users[user_id].add(self.channel_name)

        await self.accept()

        # 发送连接成功消息
        await self.send(json.dumps({
            'type': 'connection_established',
            'user_id': user_id,
            'message': '连接成功'
        }))

    async def disconnect(self, close_code):
        """处理WebSocket断开连接"""
        if hasattr(self, 'user_id'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

            # 从连接记录中删除
            if self.user_id in self.connected_users:
                self.connected_users[self.user_id].discard(self.channel_name)
                if not self.connected_users[self.user_id]:
                    del self.connected_users[self.user_id]

    async def receive(self, text_data):
        """处理接收到的消息"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')

            if message_type == 'send_message':
                await self.handle_send_message(data)
            elif message_type == 'mark_as_read':
                await self.handle_mark_as_read(data)
            elif message_type == 'ping':
                await self.send(json.dumps({'type': 'pong'}))
            else:
                await self.send_error('未知的消息类型')

        except json.JSONDecodeError:
            await self.send_error('无效的JSON数据')
        except Exception as e:
            await self.send_error(f'处理消息失败: {str(e)}')

    async def handle_send_message(self, data):
        """处理发送消息"""
        recipient_uid = data.get('recipient_uid')
        content = data.get('content')

        if not recipient_uid or not content:
            await self.send_error('缺少必要字段')
            return

        try:
            # 同步调用数据库操作（使用 asyncio 包装）
            loop = asyncio.get_event_loop()
            mid = await loop.run_in_executor(
                None,
                message_db.create_message,
                self.user_id,
                int(recipient_uid),
                str(content)
            )

            if mid:
                # 构造消息对象
                message_obj = {
                    'mid': mid,
                    'sender_uid': self.user_id,
                    'recipient_uid': int(recipient_uid),
                    'content': content,
                    'created_at': now().isoformat(),
                    'is_read': False
                }

                # 发送给接收者
                await self.channel_layer.group_send(
                    f'user_{recipient_uid}',
                    {
                        'type': 'message_receive',
                        'data': message_obj
                    }
                )

                # 确认发送者
                await self.send(json.dumps({
                    'type': 'message_sent',
                    'data': message_obj
                }))
            else:
                await self.send_error('保存消息失败')

        except Exception as e:
            await self.send_error(f'发送消息失败: {str(e)}')

    async def handle_mark_as_read(self, data):
        """处理标记消息已读"""
        mid_list = data.get('mid_list', [])

        if not mid_list:
            return

        try:
            loop = asyncio.get_event_loop()
            for mid in mid_list:
                await loop.run_in_executor(
                    None,
                    message_db.mark_as_read,
                    mid
                )

            # 发送确认
            await self.send(json.dumps({
                'type': 'read_marked',
                'mid_list': mid_list
            }))

        except Exception as e:
            await self.send_error(f'标记已读失败: {str(e)}')

    # 接收来自其他连接的消息
    async def message_receive(self, event):
        """通过组接收其他用户发送的消息"""
        message_data = event['data']

        # 发送给前端
        await self.send(json.dumps({
            'type': 'new_message',
            'data': message_data
        }))

    async def send_error(self, message):
        """发送错误消息"""
        await self.send(json.dumps({
            'type': 'error',
            'message': message
        }))
