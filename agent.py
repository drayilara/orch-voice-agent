from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import (
    openai,
    noise_cancellation,
    silero
)
import json

print("🚀 Script starting: Importing modules...")

load_dotenv()
print("✅ Environment variables loaded.")


class SimulatorAgent(Agent):
    def __init__(self, instructions: str) -> None:
        super().__init__(instructions=instructions)


async def entrypoint(ctx: agents.JobContext):

    try:
        metadata_str = ctx.job.metadata
        if not metadata_str:
            metadata = {}
        else:
            metadata = json.loads(metadata_str)

        instructions = metadata.get("instructions", "You are a helpful simulator for a doctor preparing for the PLAB 2 exam.")
        voice = metadata.get("voice", "coral")
        vad = silero.VAD.load(min_silence_duration=0.35)

        stt = openai.STT(
                model="gpt-4o-mini-transcribe",
                language="en",
                detect_language=False,
        )
        print("📝 STT configured with model gpt-4o-mini-transcribe.")

        llm = openai.realtime.RealtimeModel(
            voice=voice,
            model="gpt-4o-mini-realtime-preview-2024-12-17",
        )

        session = AgentSession(
            vad=vad,
            stt=stt,
            llm=llm,
        )

        agent_instance = SimulatorAgent(instructions=instructions)

        room_input_options = RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        )

        await session.start(
            room=ctx.room,
            agent=agent_instance,
            room_input_options=room_input_options,
        )

        await ctx.connect()


    except json.JSONDecodeError as e:
        print(f"❌ ERROR: Failed to decode JSON metadata: {e}")
        print(f"Metadata string that caused error: {metadata_str}")
    except Exception as e:
        print(f"❌ An unexpected error occurred in entrypoint: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n🔄 --- Main execution block ---")
    print("🔧 Initializing WorkerOptions and running app...")
    try:
        agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint, agent_name="SIMULATION_AGENT"))
        print("🚪 Application shut down gracefully.")
    except Exception as e:
        print(f"❌ An critical error occurred in __main__: {e}")
        import traceback
        traceback.print_exc()