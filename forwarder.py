import os
import json
import asyncio
from telethon import TelegramClient
from telethon.sessions import StringSession

api_id = int(os.environ['API_ID'])
api_hash = os.environ['API_HASH']
session_str = os.environ['SESSION_STRING']

source_chats = [
    -1004481901060,  # RTJobs - Data / AI / Analytics
    -1003988370005,  # RTJobs - Accounting / Finance / Banking
    -1001372996516,  # فرص ايجينكس
    8595579625       # Loki
]
destination_chat = 9064440595
state_file = 'last_ids.json'

if os.path.exists(state_file):
    with open(state_file, 'r') as f:
        last_ids = json.load(f)
else:
    last_ids = {}

async def main():
    async with TelegramClient(StringSession(session_str), api_id, api_hash) as client:
        # تحميل قائمة المحادثات لتعريف الأرقام (Entities) في السحابة
        await client.get_dialogs()
        
        dest_entity = await client.get_input_entity(destination_chat)

        for chat_id in source_chats:
            chat_key = str(chat_id)
            last_id = last_ids.get(chat_key, 0)
            
            try:
                source_entity = await client.get_input_entity(chat_id)
                limit = 1 if last_id == 0 else 20
                messages = await client.get_messages(source_entity, limit=limit)
                
                new_msgs = [m for m in reversed(messages) if m.id > last_id]
                
                for msg in new_msgs:
                    await msg.forward_to(dest_entity)
                    await asyncio.sleep(1)
                    await client.send_message(dest_entity, "قدم")
                    last_ids[chat_key] = msg.id
                    print(f"✅ تم تحويل رسالة {msg.id} من {chat_id} وإرسال أمر قدم")
                    await asyncio.sleep(2)
            except Exception as e:
                print(f"❌ خطأ في {chat_id}: {e}")

    with open(state_file, 'w') as f:
        json.dump(last_ids, f)

asyncio.run(main())