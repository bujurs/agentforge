
from PIL import Image, ImageDraw, ImageFont
import subprocess, os

os.makedirs('/root/agentforge/frames', exist_ok=True)

frames = [
    {"title": "AgentForge", "subtitle": "Multi-Agent Orchestration Platform\nCreate · Configure · Orchestrate", "color": "#0a0a0f", "text_color": "#6366f1"},
    {"title": "Agent Fleet", "subtitle": "Atlas (Researcher) · Nexus (Coder)\nSentinel (Reviewer) · Forge (Executor)", "color": "#0a0a0f", "text_color": "#22c55e"},
    {"title": "Event-Driven Architecture", "subtitle": "Pub/Sub EventBus · Task DAG\nParallel Execution · Real-time Updates", "color": "#0a0a0f", "text_color": "#8b5cf6"},
    {"title": "Workflow Engine", "subtitle": "Research & Write · Code Review\nBrainstorm · Custom Pipelines", "color": "#0a0a0f", "text_color": "#f59e0b"},
    {"title": "Tool Registry", "subtitle": "WebSearch · CodeExecution\nFileOps · Custom Plugins", "color": "#0a0a0f", "text_color": "#ef4444"},
    {"title": "Performance Metrics", "subtitle": "94.5% Success Rate · 48.2K Tokens\n2.0s Avg Duration · 127 Tasks", "color": "#0a0a0f", "text_color": "#06b6d4"},
    {"title": "Production Ready", "subtitle": "FastAPI + WebSocket · Tailwind CSS\nAsync Patterns · Type Hints · Tests", "color": "#0a0a0f", "text_color": "#10b981"},
    {"title": "AgentForge v2.0", "subtitle": "github.com/bujurs/agentforge\nBuilt with ❤️ for the AI Agent Community", "color": "#0a0a0f", "text_color": "#6366f1"},
]

for i, frame in enumerate(frames):
    img = Image.new('RGB', (1280, 720), frame["color"])
    draw = ImageDraw.Draw(img)
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        subtitle_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    except:
        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
    
    # Center title
    title_bbox = draw.textbbox((0, 0), frame["title"], font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    draw.text(((1280 - title_width) / 2, 250), frame["title"], fill=frame["text_color"], font=title_font)
    
    # Center subtitle lines
    y_offset = 350
    for line in frame["subtitle"].split('\n'):
        line_bbox = draw.textbbox((0, 0), line, font=subtitle_font)
        line_width = line_bbox[2] - line_bbox[0]
        draw.text(((1280 - line_width) / 2, y_offset), line, fill="#e2e8f0", font=subtitle_font)
        y_offset += 45
    
    img.save(f'/root/agentforge/frames/frame_{i:03d}.png')

# Stitch with ffmpeg
subprocess.run([
    'ffmpeg', '-y',
    '-framerate', '0.5',
    '-i', '/root/agentforge/frames/frame_%03d.png',
    '-c:v', 'libx264',
    '-pix_fmt', 'yuv420p',
    '-vf', 'scale=1280:720',
    '/root/agentforge/demo.mp4'
], capture_output=True)

print("Video created: /root/agentforge/demo.mp4")
print(f"Frames: {len(frames)}")
