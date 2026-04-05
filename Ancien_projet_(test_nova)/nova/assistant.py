"""
🎙️ Assistant Vocal Intelligent
Combine Nova Sonic (voix) + Strands Agent (Claude Opus raisonnement + outils)

Architecture:
  Utilisateur parle → Nova Sonic écoute → Tool "askAssistant" → Strands Agent (Claude Opus)
  → Raisonnement + Tools (météo, calcul, heure, recherche, mémoire)
  → Réponse texte → Nova Sonic parle

Lancement: python assistant.py [--debug]
"""

import os
import asyncio
import base64
import json
import uuid
import warnings
import pyaudio
import pytz
import datetime
import time
import inspect
import boto3

from strands import Agent
from strands.models import BedrockModel
from strands.tools import tool

from aws_sdk_bedrock_runtime.client import (
    BedrockRuntimeClient,
    InvokeModelWithBidirectionalStreamOperationInput,
)
from aws_sdk_bedrock_runtime.models import (
    InvokeModelWithBidirectionalStreamInputChunk,
    BidirectionalInputPayloadPart,
)
from aws_sdk_bedrock_runtime.config import Config
from smithy_aws_core.identity.environment import EnvironmentCredentialsResolver

warnings.filterwarnings("ignore")

# ─── Configuration ───────────────────────────────────────────────
REGION = "us-east-1"
NOVA_SONIC_MODEL = "amazon.nova-2-sonic-v1:0"
CLAUDE_MODEL = "us.anthropic.claude-opus-4-6-v1"
INPUT_SAMPLE_RATE = 16000
OUTPUT_SAMPLE_RATE = 24000
CHANNELS = 1
FORMAT = pyaudio.paInt16
CHUNK_SIZE = 1024
DEBUG = False

# ─── Mémoire de conversation ────────────────────────────────────
conversation_memory = []


# ─── Debug ───────────────────────────────────────────────────────
def debug_print(message):
    if DEBUG:
        fn = inspect.stack()[1].function
        if fn in ("time_it", "time_it_async"):
            fn = inspect.stack()[2].function
        ts = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[{ts}] {fn}: {message}")


def time_it(label, func):
    t0 = time.perf_counter()
    r = func()
    debug_print(f"{label}: {time.perf_counter() - t0:.4f}s")
    return r


async def time_it_async(label, func):
    t0 = time.perf_counter()
    r = await func()
    debug_print(f"{label}: {time.perf_counter() - t0:.4f}s")
    return r


# ═══════════════════════════════════════════════════════════════════
# STRANDS AGENT - Cerveau de l'assistant
# ═══════════════════════════════════════════════════════════════════

def create_strands_agent():
    """Crée l'agent Strands avec Claude Opus et les outils."""
    bedrock_model = BedrockModel(
        model_id=CLAUDE_MODEL,
        region_name=REGION,
        temperature=0.3,
    )

    system_prompt = """Tu es un assistant vocal intelligent et amical qui parle français.
Tu réponds de manière concise et naturelle, comme dans une conversation orale.
Tes réponses doivent être courtes (2-4 phrases max) car elles seront lues à voix haute.
Tu as accès à plusieurs outils pour aider l'utilisateur. Utilise-les systématiquement.
Ne mentionne jamais que tu es une IA ou un modèle de langage.
Sois direct, chaleureux et utile."""

    agent = Agent(
        model=bedrock_model,
        system_prompt=system_prompt,
        tools=[get_current_datetime, calculate, remember, recall, set_timer, get_weather_info, web_search],
        callback_handler=None,  # Pas de streaming console
    )
    return agent


# ─── Strands Tools ───────────────────────────────────────────────

@tool
def get_current_datetime() -> str:
    """Obtient la date et l'heure actuelles en France.
    Utilise cet outil quand l'utilisateur demande l'heure ou la date."""
    paris_tz = pytz.timezone("Europe/Paris")
    now = datetime.datetime.now(paris_tz)
    return json.dumps({
        "heure": now.strftime("%H:%M"),
        "date": now.strftime("%A %d %B %Y"),
        "jour_semaine": now.strftime("%A"),
        "timezone": "Europe/Paris"
    }, ensure_ascii=False)


@tool
def calculate(expression: str) -> str:
    """Effectue un calcul mathématique.
    Utilise cet outil pour des opérations mathématiques.
    
    Args:
        expression: L'expression mathématique à calculer (ex: "2 + 2", "sqrt(16)", "15 * 3.14")
    """
    import math
    # Contexte sûr pour eval
    safe_dict = {
        "abs": abs, "round": round, "min": min, "max": max,
        "pow": pow, "sum": sum, "int": int, "float": float,
        "sqrt": math.sqrt, "pi": math.pi, "e": math.e,
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "log": math.log, "log10": math.log10, "log2": math.log2,
        "ceil": math.ceil, "floor": math.floor,
    }
    try:
        result = eval(expression, {"__builtins__": {}}, safe_dict)
        return json.dumps({"expression": expression, "résultat": result}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erreur": str(e)}, ensure_ascii=False)


@tool
def remember(info: str) -> str:
    """Mémorise une information importante mentionnée par l'utilisateur.
    Utilise cet outil quand l'utilisateur te demande de retenir quelque chose.
    
    Args:
        info: L'information à mémoriser
    """
    conversation_memory.append({
        "type": "memory",
        "content": info,
        "timestamp": datetime.datetime.now().isoformat()
    })
    return json.dumps({
        "status": "mémorisé",
        "info": info,
        "total_memories": len(conversation_memory)
    }, ensure_ascii=False)


@tool
def recall() -> str:
    """Rappelle toutes les informations mémorisées.
    Utilise cet outil quand l'utilisateur demande ce que tu as retenu."""
    memories = [m for m in conversation_memory if m["type"] == "memory"]
    if not memories:
        return json.dumps({"message": "Aucune information mémorisée."}, ensure_ascii=False)
    return json.dumps({
        "memories": [m["content"] for m in memories],
        "count": len(memories)
    }, ensure_ascii=False)


@tool
def set_timer(minutes: int, label: str = "minuteur") -> str:
    """Crée un minuteur/rappel.
    
    Args:
        minutes: Nombre de minutes pour le minuteur
        label: Description du minuteur
    """
    end_time = datetime.datetime.now() + datetime.timedelta(minutes=minutes)
    return json.dumps({
        "label": label,
        "durée_minutes": minutes,
        "fin_prévue": end_time.strftime("%H:%M"),
        "message": f"Minuteur '{label}' créé pour {minutes} minutes. Il se terminera à {end_time.strftime('%H:%M')}."
    }, ensure_ascii=False)


@tool
def get_weather_info(city: str = "Paris") -> str:
    """Donne des informations météo simulées pour une ville.
    
    Args:
        city: Nom de la ville
    """
    # Simulation météo (en production, connecter à une API météo)
    import random
    random.seed(hash(city + datetime.date.today().isoformat()))
    temp = random.randint(5, 30)
    conditions = random.choice(["ensoleillé", "nuageux", "pluvieux", "partiellement nuageux", "orageux"])
    humidity = random.randint(30, 90)
    return json.dumps({
        "ville": city,
        "température": f"{temp}°C",
        "conditions": conditions,
        "humidité": f"{humidity}%",
        "note": "Données simulées - connecter à une API météo réelle en production"
    }, ensure_ascii=False)


@tool
def web_search(query: str) -> str:
    """Effectue une recherche sur internet via DuckDuckGo.
    Utilise cet outil quand l'utilisateur pose une question factuelle,
    demande des actualités, ou cherche des informations récentes.
    
    Args:
        query: La requête de recherche
    """
    from duckduckgo_search import DDGS
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return json.dumps({"message": "Aucun résultat trouvé.", "query": query}, ensure_ascii=False)
        formatted = []
        for r in results:
            formatted.append({
                "titre": r.get("title", ""),
                "résumé": r.get("body", ""),
                "url": r.get("href", ""),
            })
        return json.dumps({"query": query, "résultats": formatted}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erreur": str(e), "query": query}, ensure_ascii=False)


# ─── Agent global ────────────────────────────────────────────────
strands_agent = None


def get_agent():
    global strands_agent
    if strands_agent is None:
        strands_agent = create_strands_agent()
    return strands_agent


def ask_strands_agent(question: str) -> str:
    """Envoie une question au Strands Agent et retourne la réponse texte."""
    agent = get_agent()
    try:
        result = agent(question)
        return str(result)
    except Exception as e:
        debug_print(f"Erreur Strands: {e}")
        return f"Désolé, j'ai rencontré un problème : {str(e)}"


# ═══════════════════════════════════════════════════════════════════
# NOVA SONIC - Interface vocale
# ═══════════════════════════════════════════════════════════════════

class VoiceAssistant:
    """Assistant vocal combinant Nova Sonic + Strands Agent."""

    # Event templates
    START_SESSION_EVENT = json.dumps({
        "event": {"sessionStart": {"inferenceConfiguration": {"maxTokens": 1024, "topP": 0.9, "temperature": 0.7}}}
    })

    CONTENT_START_AUDIO = '''{
        "event": {
            "contentStart": {
                "promptName": "%s",
                "contentName": "%s",
                "type": "AUDIO",
                "interactive": true,
                "role": "USER",
                "audioInputConfiguration": {
                    "mediaType": "audio/lpcm",
                    "sampleRateHertz": 16000,
                    "sampleSizeBits": 16,
                    "channelCount": 1,
                    "audioType": "SPEECH",
                    "encoding": "base64"
                }
            }
        }
    }'''

    AUDIO_EVENT = '''{
        "event": {
            "audioInput": {
                "promptName": "%s",
                "contentName": "%s",
                "content": "%s"
            }
        }
    }'''

    TEXT_CONTENT_START = '''{
        "event": {
            "contentStart": {
                "promptName": "%s",
                "contentName": "%s",
                "type": "TEXT",
                "role": "%s",
                "interactive": false,
                "textInputConfiguration": {"mediaType": "text/plain"}
            }
        }
    }'''

    TEXT_INPUT = '''{
        "event": {
            "textInput": {
                "promptName": "%s",
                "contentName": "%s",
                "content": "%s"
            }
        }
    }'''

    TOOL_CONTENT_START = '''{
        "event": {
            "contentStart": {
                "promptName": "%s",
                "contentName": "%s",
                "interactive": false,
                "type": "TOOL",
                "role": "TOOL",
                "toolResultInputConfiguration": {
                    "toolUseId": "%s",
                    "type": "TEXT",
                    "textInputConfiguration": {"mediaType": "text/plain"}
                }
            }
        }
    }'''

    CONTENT_END = '''{
        "event": {
            "contentEnd": {"promptName": "%s", "contentName": "%s"}
        }
    }'''

    PROMPT_END = '''{
        "event": {"promptEnd": {"promptName": "%s"}}
    }'''

    SESSION_END = '{"event": {"sessionEnd": {}}}'

    def __init__(self):
        self.region = REGION
        self.model_id = NOVA_SONIC_MODEL
        self.prompt_name = str(uuid.uuid4())
        self.content_name = str(uuid.uuid4())
        self.audio_content_name = str(uuid.uuid4())

        # Queues
        self.audio_input_queue = asyncio.Queue()
        self.audio_output_queue = asyncio.Queue()

        # State
        self.is_active = False
        self.is_model_speaking = False
        self.barge_in = False
        self.role = None
        self.display_assistant_text = False

        # Tool state
        self.toolUseContent = ""
        self.toolUseId = ""
        self.toolName = ""

        # Client
        self.bedrock_client = None
        self.stream_response = None
        self.response_task = None

    def _init_client(self):
        """Initialise le client Bedrock avec les credentials Roles Anywhere."""
        session = boto3.Session()
        creds = session.get_credentials().get_frozen_credentials()
        os.environ["AWS_ACCESS_KEY_ID"] = creds.access_key
        os.environ["AWS_SECRET_ACCESS_KEY"] = creds.secret_key
        if creds.token:
            os.environ["AWS_SESSION_TOKEN"] = creds.token
        os.environ["AWS_DEFAULT_REGION"] = self.region

        config = Config(
            endpoint_uri=f"https://bedrock-runtime.{self.region}.amazonaws.com",
            region=self.region,
            aws_credentials_identity_resolver=EnvironmentCredentialsResolver(),
        )
        self.bedrock_client = BedrockRuntimeClient(config=config)

    def _build_prompt_start(self):
        """Construit le promptStart avec la config de l'assistant et le tool askAssistant."""
        ask_assistant_schema = json.dumps({
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "La question ou demande de l'utilisateur à envoyer à l'assistant intelligent"
                }
            },
            "required": ["question"]
        })

        get_datetime_schema = json.dumps({
            "type": "object",
            "properties": {},
            "required": []
        })

        return json.dumps({
            "event": {
                "promptStart": {
                    "promptName": self.prompt_name,
                    "textOutputConfiguration": {"mediaType": "text/plain"},
                    "audioOutputConfiguration": {
                        "mediaType": "audio/lpcm",
                        "sampleRateHertz": 24000,
                        "sampleSizeBits": 16,
                        "channelCount": 1,
                        "voiceId": "tiffany",
                        "encoding": "base64",
                        "audioType": "SPEECH",
                    },
                    "toolUseOutputConfiguration": {"mediaType": "application/json"},
                    "toolConfiguration": {
                        "tools": [
                            {
                                "toolSpec": {
                                    "name": "askAssistant",
                                    "description": "Envoie une question complexe à l'assistant intelligent qui peut faire des recherches, des calculs, donner la météo, mémoriser des informations, etc. Utilise cet outil pour TOUTES les questions qui nécessitent du raisonnement ou des informations factuelles.",
                                    "inputSchema": {"json": ask_assistant_schema},
                                }
                            },
                            {
                                "toolSpec": {
                                    "name": "getDateTimeTool",
                                    "description": "Obtient la date et l'heure actuelles",
                                    "inputSchema": {"json": get_datetime_schema},
                                }
                            },
                        ]
                    },
                }
            }
        })

    async def initialize(self):
        """Initialise la connexion Nova Sonic."""
        if not self.bedrock_client:
            self._init_client()

        self.stream_response = await time_it_async(
            "invoke_bidirectional",
            lambda: self.bedrock_client.invoke_model_with_bidirectional_stream(
                InvokeModelWithBidirectionalStreamOperationInput(model_id=self.model_id)
            ),
        )
        self.is_active = True

        # System prompt pour Nova Sonic
        system_prompt = (
            "Tu es un assistant vocal intelligent et amical qui parle français. "
            "Pour TOUTES les questions complexes, factuelles, de calcul, de météo, ou de mémoire, "
            "utilise TOUJOURS l'outil askAssistant. "
            "Lis la réponse de l'outil à voix haute de manière naturelle. "
            "Pour les questions simples comme 'bonjour', réponds directement. "
            "Sois concis et naturel."
        )

        prompt_event = self._build_prompt_start()
        text_start = self.TEXT_CONTENT_START % (self.prompt_name, self.content_name, "SYSTEM")
        text_input = self.TEXT_INPUT % (self.prompt_name, self.content_name, system_prompt)
        text_end = self.CONTENT_END % (self.prompt_name, self.content_name)

        for event in [self.START_SESSION_EVENT, prompt_event, text_start, text_input, text_end]:
            await self._send(event)
            await asyncio.sleep(0.1)

        self.response_task = asyncio.create_task(self._process_responses())
        asyncio.create_task(self._process_audio_input())

        await asyncio.sleep(0.1)
        debug_print("Stream initialized")
        return self

    async def _send(self, event_json):
        """Envoie un événement au stream."""
        if not self.stream_response or not self.is_active:
            return
        event = InvokeModelWithBidirectionalStreamInputChunk(
            value=BidirectionalInputPayloadPart(bytes_=event_json.encode("utf-8"))
        )
        try:
            await self.stream_response.input_stream.send(event)
            if DEBUG:
                try:
                    etype = list(json.loads(event_json).get("event", {}).keys())
                    debug_print(f"→ {etype}")
                except Exception:
                    pass
        except Exception as e:
            debug_print(f"Send error: {e}")

    async def _process_audio_input(self):
        """Traite l'audio du micro et l'envoie à Nova Sonic."""
        while self.is_active:
            try:
                data = await self.audio_input_queue.get()
                if self.is_model_speaking:
                    continue
                audio_bytes = data.get("audio_bytes")
                if not audio_bytes:
                    continue
                blob = base64.b64encode(audio_bytes).decode("utf-8")
                event = self.AUDIO_EVENT % (self.prompt_name, self.audio_content_name, blob)
                await self._send(event)
            except asyncio.CancelledError:
                break
            except Exception as e:
                debug_print(f"Audio input error: {e}")

    def add_audio_chunk(self, audio_bytes):
        self.audio_input_queue.put_nowait({"audio_bytes": audio_bytes})

    async def _process_responses(self):
        """Traite les réponses de Nova Sonic."""
        try:
            while self.is_active:
                try:
                    output = await self.stream_response.await_output()
                    result = await output[1].receive()
                    if not (result.value and result.value.bytes_):
                        continue

                    data = json.loads(result.value.bytes_.decode("utf-8"))

                    if "event" not in data:
                        continue

                    evt = data["event"]

                    if "completionStart" in evt:
                        self.is_model_speaking = True
                        debug_print("completionStart")

                    elif "contentStart" in evt:
                        cs = evt["contentStart"]
                        self.role = cs.get("role", self.role)
                        if self.role == "ASSISTANT":
                            self.is_model_speaking = True
                        if "additionalModelFields" in cs:
                            try:
                                af = json.loads(cs["additionalModelFields"])
                                self.display_assistant_text = af.get("generationStage") == "SPECULATIVE"
                            except Exception:
                                pass

                    elif "textOutput" in evt:
                        text = evt["textOutput"]["content"]
                        if '{ "interrupted" : true }' in text:
                            self.barge_in = True
                        elif self.role == "ASSISTANT" and self.display_assistant_text:
                            print(f"🤖 {text}")
                        elif self.role == "USER":
                            print(f"👤 {text}")

                    elif "audioOutput" in evt:
                        self.is_model_speaking = True
                        audio = base64.b64decode(evt["audioOutput"]["content"])
                        await self.audio_output_queue.put(audio)

                    elif "toolUse" in evt:
                        self.toolUseContent = evt["toolUse"]
                        self.toolName = evt["toolUse"]["toolName"]
                        self.toolUseId = evt["toolUse"]["toolUseId"]
                        debug_print(f"Tool: {self.toolName} (ID: {self.toolUseId})")

                    elif "contentEnd" in evt:
                        ce = evt["contentEnd"]
                        if ce.get("type") == "TOOL":
                            # Process tool call
                            asyncio.create_task(self._handle_tool())
                        if self.role == "ASSISTANT":
                            self.is_model_speaking = False
                        debug_print("contentEnd")

                    elif "completionEnd" in evt:
                        self.is_model_speaking = False
                        debug_print("completionEnd")

                    elif "usageEvent" in evt:
                        debug_print(f"Usage: {evt['usageEvent'].get('totalTokens', '?')} tokens")

                except StopAsyncIteration:
                    break
                except Exception as e:
                    if "ValidationException" in str(e):
                        print(f"⚠️ Erreur de validation: {e}")
                    else:
                        print(f"⚠️ Erreur: {e}")
                    break
        except Exception as e:
            print(f"⚠️ Erreur fatale: {e}")
        finally:
            self.is_active = False

    async def _handle_tool(self):
        """Gère l'appel d'outil — délègue à Strands Agent."""
        tool_name = self.toolName
        tool_content = self.toolUseContent
        tool_use_id = self.toolUseId
        content_name = str(uuid.uuid4())

        try:
            debug_print(f"Processing tool: {tool_name}")

            if tool_name == "askAssistant":
                # 🧠 Déléguer à Strands Agent (Claude Opus)
                content_data = json.loads(tool_content.get("content", "{}"))
                question = content_data.get("question", "")
                print(f"🧠 Réflexion en cours... ({question[:50]})")

                # Exécuter dans un thread pour ne pas bloquer l'event loop
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(None, ask_strands_agent, question)
                tool_result = {"response": result}
                print(f"💡 Réponse: {result[:100]}...")

            elif tool_name == "getDateTimeTool":
                paris_tz = pytz.timezone("Europe/Paris")
                now = datetime.datetime.now(paris_tz)
                tool_result = {
                    "formattedTime": now.strftime("%H:%M"),
                    "date": now.strftime("%Y-%m-%d"),
                    "dayOfWeek": now.strftime("%A"),
                    "timezone": "Europe/Paris",
                }
            else:
                tool_result = {"error": f"Outil inconnu: {tool_name}"}

            # Envoyer le résultat à Nova Sonic
            await self._send(self.TOOL_CONTENT_START % (self.prompt_name, content_name, tool_use_id))

            result_event = json.dumps({
                "event": {
                    "toolResult": {
                        "promptName": self.prompt_name,
                        "contentName": content_name,
                        "content": json.dumps(tool_result, ensure_ascii=False),
                    }
                }
            })
            await self._send(result_event)
            await self._send(self.CONTENT_END % (self.prompt_name, content_name))

        except Exception as e:
            debug_print(f"Tool error: {e}")
            try:
                await self._send(self.TOOL_CONTENT_START % (self.prompt_name, content_name, tool_use_id))
                err = json.dumps({"event": {"toolResult": {
                    "promptName": self.prompt_name,
                    "contentName": content_name,
                    "content": json.dumps({"error": str(e)}),
                }}})
                await self._send(err)
                await self._send(self.CONTENT_END % (self.prompt_name, content_name))
            except Exception:
                pass

    async def close(self):
        if not self.is_active:
            return
        if self.response_task and not self.response_task.done():
            self.response_task.cancel()
        end_audio = self.CONTENT_END % (self.prompt_name, self.audio_content_name)
        await self._send(end_audio)
        await self._send(self.PROMPT_END % self.prompt_name)
        await self._send(self.SESSION_END)
        self.is_active = False
        if self.stream_response:
            await self.stream_response.input_stream.close()


# ═══════════════════════════════════════════════════════════════════
# AUDIO STREAMER
# ═══════════════════════════════════════════════════════════════════

class AudioStreamer:
    def __init__(self, assistant: VoiceAssistant):
        self.assistant = assistant
        self.is_streaming = False
        self.loop = asyncio.get_event_loop()

        self.p = time_it("PyAudio", pyaudio.PyAudio)
        self.input_stream = time_it("InputStream", lambda: self.p.open(
            format=FORMAT, channels=CHANNELS, rate=INPUT_SAMPLE_RATE,
            input=True, frames_per_buffer=CHUNK_SIZE,
            stream_callback=self.input_callback,
        ))
        self.output_stream = time_it("OutputStream", lambda: self.p.open(
            format=FORMAT, channels=CHANNELS, rate=OUTPUT_SAMPLE_RATE,
            output=True, frames_per_buffer=CHUNK_SIZE,
        ))

    def input_callback(self, in_data, frame_count, time_info, status):
        if self.is_streaming and in_data and not self.assistant.is_model_speaking:
            asyncio.run_coroutine_threadsafe(
                self._send_audio(in_data), self.loop
            )
        return (None, pyaudio.paContinue)

    async def _send_audio(self, data):
        try:
            self.assistant.add_audio_chunk(data)
        except Exception as e:
            if self.is_streaming:
                debug_print(f"Audio error: {e}")

    async def play_output(self):
        was_playing = False
        while self.is_streaming:
            try:
                if self.assistant.barge_in:
                    while not self.assistant.audio_output_queue.empty():
                        try:
                            self.assistant.audio_output_queue.get_nowait()
                        except asyncio.QueueEmpty:
                            break
                    self.assistant.barge_in = False
                    self.assistant.is_model_speaking = False
                    was_playing = False
                    await asyncio.sleep(0.05)
                    continue

                audio = await asyncio.wait_for(
                    self.assistant.audio_output_queue.get(), timeout=0.1
                )

                if audio and self.is_streaming:
                    was_playing = True
                    self.assistant.is_model_speaking = True
                    for i in range(0, len(audio), CHUNK_SIZE):
                        if not self.is_streaming:
                            break
                        chunk = audio[i : i + CHUNK_SIZE]
                        await asyncio.get_event_loop().run_in_executor(
                            None, self.output_stream.write, chunk
                        )
                        await asyncio.sleep(0.001)

            except asyncio.TimeoutError:
                if was_playing and self.assistant.audio_output_queue.empty():
                    was_playing = False
                    await asyncio.sleep(1.5)
                    self.assistant.is_model_speaking = False
                    debug_print("Mic unmuted")
                continue
            except Exception as e:
                if self.is_streaming:
                    debug_print(f"Playback error: {e}")
                await asyncio.sleep(0.05)

    async def start(self):
        if self.is_streaming:
            return

        # Send audio content start
        start_event = self.assistant.CONTENT_START_AUDIO % (
            self.assistant.prompt_name, self.assistant.audio_content_name
        )
        await self.assistant._send(start_event)

        self.is_streaming = True
        if not self.input_stream.is_active():
            self.input_stream.start_stream()

        self.output_task = asyncio.create_task(self.play_output())

        # Wait for Enter to stop
        await asyncio.get_event_loop().run_in_executor(None, input)
        await self.stop()

    async def stop(self):
        if not self.is_streaming:
            return
        self.is_streaming = False

        if hasattr(self, "output_task") and not self.output_task.done():
            self.output_task.cancel()
            await asyncio.gather(self.output_task, return_exceptions=True)

        if self.input_stream and self.input_stream.is_active():
            self.input_stream.stop_stream()
        if self.input_stream:
            self.input_stream.close()
        if self.output_stream and self.output_stream.is_active():
            self.output_stream.stop_stream()
        if self.output_stream:
            self.output_stream.close()
        if self.p:
            self.p.terminate()

        await self.assistant.close()


# ═══════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════

async def main(debug=False):
    global DEBUG
    DEBUG = debug

    print("╔══════════════════════════════════════════════════╗")
    print("║  🎙️  Assistant Vocal Intelligent                 ║")
    print("║  Nova Sonic + Strands Agent (Claude Opus)       ║")
    print("╠══════════════════════════════════════════════════╣")
    print("║  Parlez dans votre micro, l'assistant écoute.   ║")
    print("║  Appuyez sur Entrée pour quitter.               ║")
    print("║                                                  ║")
    print("║  Capacités:                                      ║")
    print("║   🕐 Heure & date    📐 Calculs                 ║")
    print("║   🌤️  Météo           🧠 Mémoire                 ║")
    print("║   ⏱️  Minuteurs       💬 Conversation            ║")
    print("╚══════════════════════════════════════════════════╝")
    print()

    # Pré-charger l'agent Strands
    print("⏳ Initialisation de l'agent intelligent...")
    get_agent()
    print("✅ Agent prêt (Claude Opus)")

    # Initialiser Nova Sonic
    print("⏳ Connexion à Nova Sonic...")
    assistant = VoiceAssistant()
    streamer = AudioStreamer(assistant)
    await time_it_async("init_stream", assistant.initialize)
    print("✅ Nova Sonic connecté")
    print()
    print("🎙️  Parlez maintenant ! (Entrée = quitter)")
    print("─" * 50)

    try:
        await streamer.start()
    except KeyboardInterrupt:
        print("\n👋 Au revoir !")
    finally:
        await streamer.stop()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Assistant Vocal Intelligent")
    parser.add_argument("--debug", action="store_true", help="Mode debug")
    args = parser.parse_args()

    try:
        asyncio.run(main(debug=args.debug))
    except Exception as e:
        print(f"Erreur: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()
