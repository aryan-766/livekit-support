"""
Generate LiveKit Participant Access Token for browser testing.
"""

from livekit import api
from config import settings
import sys

def main():
    room_name = sys.argv[1] if len(sys.argv) > 1 else "support-room-1"
    participant_identity = sys.argv[2] if len(sys.argv) > 2 else "customer-user"

    token = (
        api.AccessToken(
            api_key=settings.LIVEKIT_API_KEY,
            api_secret=settings.LIVEKIT_API_SECRET
        )
        .with_identity(participant_identity)
        .with_name("Test Customer")
        .with_grants(
            api.VideoGrants(
                room_join=True,
                room=room_name,
                can_publish=True,
                can_subscribe=True,
            )
        )
        .to_jwt()
    )

    print("=" * 60)
    print("  LIVEKIT PARTICIPANT TOKEN GENERATOR")
    print("=" * 60)
    print(f"Room Name    : {room_name}")
    print(f"Server URL   : {settings.LIVEKIT_URL}")
    print(f"Token        :\n{token}")
    print("=" * 60)

if __name__ == "__main__":
    main()
