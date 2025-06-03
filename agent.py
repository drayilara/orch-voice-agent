""" from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import (
    openai,
    noise_cancellation,
    silero
)
import json

load_dotenv()



class SimulatorAgent(Agent):
    def __init__(self, instructions: str) -> None: 
        super().__init__(instructions=instructions) 

async def entrypoint(ctx: agents.JobContext):

    
    metadata = json.loads(ctx.job.metadata)
    instructions = metadata.get("instructions", "You are a helpful simulator for a doctor preparing for the PLAB 2 exam.")
    voice = metadata.get("voice", "coral")

    print("processed metadata successfully")

    session = AgentSession(
        vad=silero.VAD.load(min_silence_duration=0.35),
        stt=openai.STT(
                model="gpt-4o-mini-transcribe",
                language="en",
                detect_language=False,
        ),
        llm=openai.realtime.RealtimeModel(
            voice=voice,
            model="gpt-4o-mini-realtime-preview-2024-12-17",
        ),
    )

    await session.start(
        room=ctx.room,
        agent=SimulatorAgent(instructions=instructions),  
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await ctx.connect()

if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint, agent_name="SIMULATION_AGENT"))




 """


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
        print(f"🤖 SimulatorAgent initialized with instructions: '{instructions[:50]}...'") # Print first 50 chars of instructions

async def entrypoint(ctx: agents.JobContext):
    print("\n🏁 --- Entrypoint called ---")
    print(f"📄 Job ID: {ctx.job.id}")
    print(f"룸 Room Name: {ctx.room.name}")

    try:
        metadata_str = ctx.job.metadata
        print(f"🔍 Raw metadata string: {metadata_str}")
        if not metadata_str:
            print("⚠️ Warning: Metadata is empty. Using default values.")
            metadata = {}
        else:
            metadata = json.loads(metadata_str)
        print(f"🧩 Parsed metadata: {metadata}")

        instructions = metadata.get("instructions", "You are a helpful simulator for a doctor preparing for the PLAB 2 exam.")
        voice = metadata.get("voice", "coral")
        print(f"🗣️ Instructions set: '{instructions[:50]}...'")
        print(f"🎤 Voice set: {voice}")

        print("\n🛠️ --- Configuring AgentSession ---")
        vad = silero.VAD.load(min_silence_duration=0.35)
        print("🎙️ VAD loaded.")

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
        print(f"🧠 LLM configured with voice '{voice}' and model gpt-4o-mini-realtime-preview-2024-12-17.")

        session = AgentSession(
            vad=vad,
            stt=stt,
            llm=llm,
        )
        print("🤝 AgentSession created.")

        agent_instance = SimulatorAgent(instructions=instructions)
        print("🧑‍⚕️ SimulatorAgent instance created for session.")

        room_input_options = RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        )
        print("🎧 RoomInputOptions with noise cancellation configured.")

        print("\n▶️ --- Starting AgentSession ---")
        await session.start(
            room=ctx.room,
            agent=agent_instance,
            room_input_options=room_input_options,
        )
        print("✅ AgentSession started successfully.")

        print("\n🔗 --- Connecting to context ---")
        await ctx.connect()
        print("✅ Context connected successfully.")
        print("🎉 Entrypoint finished successfully. Agent is running.")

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