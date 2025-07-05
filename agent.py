from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import openai, silero, assemblyai, elevenlabs, google
from livekit.plugins.turn_detector.multilingual import MultilingualModel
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

        voice = metadata.get("voice", "ash")

        vad = silero.VAD.load(min_silence_duration=0.55)

        openai_llm=openai.LLM(
            model="gpt-4.1-mini-2025-04-14"
        )

        assembly_stt= assemblyai.STT()

        eleven_tts=elevenlabs.TTS(
            voice_id=voice,
            model="eleven_multilingual_v2"
        )

        openai_tts = openai.TTS(
            voice=voice,
            model="gpt-4o-mini-tts"
        )


        session = AgentSession(
            vad=vad,
            stt=assembly_stt,
            llm=openai_llm,
            tts=openai_tts,
            turn_detection=MultilingualModel(),
            max_endpointing_delay=2.0,
        )


        agent_instance = SimulatorAgent(instructions=instructions)

        await session.start(
            room=ctx.room,
            agent=agent_instance,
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
        agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint, agent_name="ORCH_VOICE_AGENT"))
        print("🚪 Application shut down gracefully.")
    except Exception as e:
        print(f"❌ An critical error occurred in __main__: {e}")
        import traceback
        traceback.print_exc()