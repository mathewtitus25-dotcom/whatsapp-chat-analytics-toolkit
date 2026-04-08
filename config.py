# Configuration file for WhatsApp Analyzer
# All project settings in one place

import os
from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# PROJECT PATHS
# ═══════════════════════════════════════════════════════════════

# Root directory
ROOT_DIR = Path(__file__).parent
DATA_DIR = ROOT_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
SRC_DIR = ROOT_DIR / "src"
SCREENSHOTS_DIR = ROOT_DIR / "screenshots"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
PROCESSED_DIR.mkdir(exist_ok=True)
SCREENSHOTS_DIR.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════
# FILE PATHS
# ═══════════════════════════════════════════════════════════════

CHAT_FILE = DATA_DIR / "chat.txt"
ANONYMIZED_FILE = DATA_DIR / "chat_anonymized.txt"
PARSED_CSV = PROCESSED_DIR / "parsed_chat.csv"
SENTIMENT_CSV = PROCESSED_DIR / "chat_with_sentiment.csv"
ANALYTICS_JSON = PROCESSED_DIR / "analytics_results.json"

# ═══════════════════════════════════════════════════════════════
# PARSING CONFIGURATION
# ═══════════════════════════════════════════════════════════════

# System message keywords
SYSTEM_KEYWORDS = [
    'messages and calls are end-to-end encrypted',
    'added', 'removed', 'left', 'changed',
    'created group', 'security code changed',
    'you were added', 'joined using',
]

# Multi-line message handling
ENABLE_MULTILINE = True

# ═══════════════════════════════════════════════════════════════
# SENTIMENT ANALYSIS CONFIGURATION
# ═══════════════════════════════════════════════════════════════

# VADER thresholds for sentiment labeling
SENTIMENT_POSITIVE_THRESHOLD = 0.05
SENTIMENT_NEGATIVE_THRESHOLD = -0.05

# ═══════════════════════════════════════════════════════════════
# ANALYTICS CONFIGURATION
# ═══════════════════════════════════════════════════════════════

# Conversation detection
CONVERSATION_GAP_MINUTES = 120  # 2 hours of silence = new conversation
RESPONSE_MAX_GAP_MINUTES = 30   # Max time to count as "response"

# Engagement classification
GHOST_MEMBER_THRESHOLD = 2.0     # <2% participation = ghost
INITIATOR_THRESHOLD = 20.0       # >20% conversation starters = initiator

# Anomaly detection
ANOMALY_STD_THRESHOLD = 2.0      # Z-score threshold for anomalies

# Topic extraction
TOP_TOPICS_COUNT = 15
MIN_TOPIC_FREQUENCY = 2

# ═══════════════════════════════════════════════════════════════
# VISUALIZATION CONFIGURATION
# ═══════════════════════════════════════════════════════════════

# Chart colors
CHART_COLORS = {
    'primary': '#378ADD',
    'secondary': '#E24B4A',
    'success': '#1D9E75',
    'warning': '#F59E0B',
    'info': '#06B6D4',
}

# Word cloud settings
WORDCLOUD_WIDTH = 800
WORDCLOUD_HEIGHT = 400
WORDCLOUD_MAX_WORDS = 100
WORDCLOUD_COLORMAP = 'plasma'

# ═══════════════════════════════════════════════════════════════
# STREAMLIT APP CONFIGURATION
# ═══════════════════════════════════════════════════════════════

APP_TITLE = "WhatsApp Chat Analytics Toolkit"
APP_ICON = "💬"
PAGE_LAYOUT = "wide"
SIDEBAR_STATE = "expanded"

# ═══════════════════════════════════════════════════════════════
# DATA GENERATION CONFIGURATION (for synthetic data)
# ═══════════════════════════════════════════════════════════════

SYNTHETIC_MESSAGE_COUNT = 1200
SYNTHETIC_DURATION_DAYS = 120
SYNTHETIC_MEMBER_COUNT = 10

# ═══════════════════════════════════════════════════════════════
# PRIVACY SETTINGS
# ═══════════════════════════════════════════════════════════════

# Files that should NEVER be committed to git
SENSITIVE_FILES = [
    'chat.txt',
    'chat_anonymized.txt',
    '*.txt',
]

# Anonymization
ANONYMIZE_PREFIX = "Member_"  # Member_A, Member_B, etc.
