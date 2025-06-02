from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import (
    openai,
    noise_cancellation,
    silero
)
from livekit.plugins.turn_detector.english import EnglishModel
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
        turn_detection=EnglishModel(),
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




