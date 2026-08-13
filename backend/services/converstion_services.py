import os

from supabase import create_client
from dotenv import load_dotenv

load_dotenv()


class ConversationService:
    def __init__(self, access_token: str):

        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")

        if not url or not key:
            raise ValueError(
                "Supabase configuration is missing"
            )

        self.supabase = create_client(
            url,
            key
        )

        self.supabase.postgrest.auth(
            access_token
        )

    def create_conversation(
        self,
        user_id: str,
        title: str | None = None
    ):

        response = (
            self.supabase
            .table("conversations")
            .insert({
                "user_id": user_id,
                "title": title
            })
            .execute()
        )

        return response.data[0]

    def get_user_conversations(
        self,
        user_id: str
    ):

        response = (
            self.supabase
            .table("conversations")
            .select("*")
            .eq("user_id", user_id)
            .order(
                "updated_at",
                desc=True
            )
            .execute()
        )

        return response.data

    def get_messages(
        self,
        conversation_id: str
    ):

        response = (
            self.supabase
            .table("messages")
            .select("*")
            .eq(
                "conversation_id",
                conversation_id
            )
            .order("created_at")
            .execute()
        )

        return response.data

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str
    ):

        response = (
            self.supabase
            .table("messages")
            .insert({
                "conversation_id": conversation_id,
                "role": role,
                "content": content
            })
            .execute()
        )

        return response.data[0]