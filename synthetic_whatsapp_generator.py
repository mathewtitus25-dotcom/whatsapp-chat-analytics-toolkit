"""
Synthetic WhatsApp Chat Generator
Generates realistic WhatsApp group chat data for testing and development
Features:
- 10-15 diverse members with unique personalities
- 1000+ messages over 3-6 months
- Realistic time patterns (morning, lunch, night activity)
- Sentiment variety (positive, negative, neutral)
- Conversation threading (responses, topics)
- Edge cases (multiline messages, system messages, emojis)
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

# ═══════════════════════════════════════════════════════════════
# STEP 1: DEFINE GROUP MEMBERS WITH PERSONALITIES
# ═══════════════════════════════════════════════════════════════

MEMBERS = [
    {"name": "Arjun", "personality": "joker", "activity": "high"},
    {"name": "Priya", "personality": "helpful", "activity": "high"},
    {"name": "Rahul", "personality": "complainer", "activity": "medium"},
    {"name": "Sneha", "personality": "motivator", "activity": "high"},
    {"name": "Vikram", "personality": "ghost", "activity": "low"},
    {"name": "Ananya", "personality": "academic", "activity": "medium"},
    {"name": "Kiran", "personality": "joker", "activity": "medium"},
    {"name": "Divya", "personality": "gossip", "activity": "high"},
    {"name": "Aditya", "personality": "neutral", "activity": "low"},
    {"name": "Meera", "personality": "cheerful", "activity": "medium"},
]

MESSAGE_TEMPLATES = {
    "joker": {
        "positive": ["😂😂😂 That's hilarious!", "lol this is too funny", "Haha I'm dying 🤣", "This made my day 😆", "Comedy gold right here"],
        "neutral": ["What's happening guys?", "Anyone online?", "Check this meme out"],
        "negative": ["Seriously? That's not funny", "This is getting old"],
    },
    "helpful": {
        "positive": ["Of course! Happy to help 😊", "Here's what I found...", "I can share my notes with you!"],
        "neutral": ["Does anyone need help with the assignment?", "Let me know if you have questions"],
        "negative": ["I'm not sure about that...", "This doesn't seem right"],
    },
    "complainer": {
        "positive": ["Finally! About time", "Well, that's something at least"],
        "neutral": ["So what's the plan?", "Anyone know what's going on?"],
        "negative": ["This is ridiculous", "Why is everything so difficult?", "I can't deal with this anymore", "This is so frustrating 😤"],
    },
    "motivator": {
        "positive": ["You got this! 💪", "Don't give up! We can do it!", "Believe in yourself! ✨", "Stay positive everyone! 🌟"],
        "neutral": ["Let's focus on the goal", "One step at a time"],
        "negative": ["Come on guys, we can't give up now"],
    },
    "academic": {
        "positive": ["I found an interesting paper on this", "This concept is fascinating!"],
        "neutral": ["Has anyone done the reading for tomorrow?", "What chapter are we on?", "Can someone explain this concept?"],
        "negative": ["This topic is too complex", "I don't understand this at all"],
    },
    "gossip": {
        "positive": ["Omg guess what I heard! 👀", "You won't believe this...", "This is wild!"],
        "neutral": ["Anyone else noticed?", "What do you think about...?"],
        "negative": ["I can't believe they did that", "That's so shady"],
    },
    "cheerful": {
        "positive": ["Good morning everyone! ☀️", "Have a great day! 😊", "Love you guys! ❤️", "Yay! So excited!"],
        "neutral": ["Hey everyone!", "What's new?", "How's everyone doing?"],
        "negative": ["Aww that's sad 😢"],
    },
    "neutral": {
        "positive": ["Nice", "Cool", "That's good"],
        "neutral": ["Ok", "Alright", "Sure", "Yeah"],
        "negative": ["Not sure about this"],
    },
    "ghost": {
        "positive": ["👍", "😊"],
        "neutral": ["Ok", "Yes", "No"],
        "negative": ["😕"],
    },
}

def get_activity_weight_by_hour(hour: int) -> float:
    """Returns activity weight for each hour (higher = more messages)"""
    if 1 <= hour <= 6:
        return 0.1
    elif 7 <= hour <= 9:
        return 0.4
    elif 10 <= hour <= 12:
        return 0.7
    elif 13 <= hour <= 15:
        return 0.6
    elif 16 <= hour <= 18:
        return 0.5
    elif 19 <= hour <= 20:
        return 0.8
    elif 21 <= hour <= 23:
        return 1.0
    else:
        return 0.3

def generate_message(member: Dict, sentiment: str = None) -> str:
    """Generate a single message based on member personality"""
    personality = member["personality"]
    
    if sentiment is None:
        if personality == "complainer":
            sentiment = random.choices(["positive", "neutral", "negative"], weights=[10, 30, 60], k=1)[0]
        elif personality in ["motivator", "cheerful"]:
            sentiment = random.choices(["positive", "neutral", "negative"], weights=[70, 25, 5], k=1)[0]
        elif personality == "ghost":
            sentiment = random.choices(["positive", "neutral", "negative"], weights=[20, 70, 10], k=1)[0]
        else:
            sentiment = random.choices(["positive", "neutral", "negative"], weights=[40, 40, 20], k=1)[0]
    
    templates = MESSAGE_TEMPLATES.get(personality, MESSAGE_TEMPLATES["neutral"])
    message = random.choice(templates.get(sentiment, templates["neutral"]))
    
    if personality != "ghost" and random.random() < 0.2:
        message += "\n" + random.choice(templates.get(sentiment, templates["neutral"]))
    
    return message

def select_next_sender(current_sender: str, members: List[Dict], recent_senders: List[str]) -> Dict:
    """Select next message sender with realistic probability"""
    weights = []
    for member in members:
        name = member["name"]
        activity = member["activity"]
        
        if activity == "high":
            weight = 10
        elif activity == "medium":
            weight = 5
        else:
            weight = 1
        
        if recent_senders[-2:] == [name, name]:
            weight *= 0.1
        
        weights.append(weight)
    
    return random.choices(members, weights=weights, k=1)[0]

def generate_whatsapp_chat(
    num_messages: int = 1200,
    start_date: datetime = None,
    duration_days: int = 120,
    output_file: str = "chat.txt"
) -> None:
    """Generate a realistic WhatsApp group chat"""
    print("🚀 Starting WhatsApp Chat Generation...")
    print(f"   Target: {num_messages} messages over {duration_days} days")
    print(f"   Members: {len(MEMBERS)}")
    print()
    
    if start_date is None:
        start_date = datetime.now() - timedelta(days=duration_days)
    
    messages = []
    current_time = start_date
    recent_senders = []
    
    for i in range(num_messages):
        if (i + 1) % 100 == 0:
            print(f"   Generated {i + 1}/{num_messages} messages...")
        
        sender = select_next_sender(recent_senders[-1] if recent_senders else None, MEMBERS, recent_senders)
        recent_senders.append(sender["name"])
        if len(recent_senders) > 5:
            recent_senders.pop(0)
        
        minutes_gap = random.choices([1, 5, 15, 30, 60, 120, 240], weights=[5, 15, 25, 20, 15, 10, 10], k=1)[0]
        hour_weight = get_activity_weight_by_hour(current_time.hour)
        if hour_weight < 0.5 and random.random() > hour_weight:
            minutes_gap *= random.randint(2, 6)
        
        current_time += timedelta(minutes=minutes_gap)
        
        if random.random() < 0.02:
            msg_content = "Messages and calls are end-to-end encrypted. No one outside of this chat can read or listen to them."
            messages.append(f"{current_time.strftime('%d/%m/%Y, %I:%M %p')} - {msg_content}")
        else:
            message_text = generate_message(sender)
            formatted_message = f"{current_time.strftime('%d/%m/%Y, %I:%M %p')} - {sender['name']}: {message_text}"
            messages.append(formatted_message)
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(messages))
    
    print()
    print("✅ Chat generation complete!")
    print(f"   Output file: {output_file}")
    print(f"   Total messages: {len(messages)}")
    print(f"   Date range: {messages[0][:17]} to {messages[-1][:17]}")
    print()
    
    print("📊 Member Statistics:")
    member_counts = {}
    for msg in messages:
        for member in MEMBERS:
            if f"- {member['name']}:" in msg:
                member_counts[member['name']] = member_counts.get(member['name'], 0) + 1
    
    for member in MEMBERS:
        count = member_counts.get(member['name'], 0)
        percentage = (count / num_messages * 100)
        print(f"   {member['name']:12} {count:4} messages ({percentage:5.2f}%) - {member['activity']} activity")

if __name__ == "__main__":
    generate_whatsapp_chat(num_messages=1200, duration_days=120, output_file="chat.txt")
    
    print()
    print("💡 Next steps:")
    print("   1. Open chat.txt to see the generated messages")
    print("   2. Run: python robust_parser.py")
    print("   3. Run: python sentiment_analyzer.py")
    print("   4. Run: python advanced_analytics.py")
