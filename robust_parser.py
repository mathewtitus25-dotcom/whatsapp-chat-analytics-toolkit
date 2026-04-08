"""
robust_parser.py - INDUSTRY-LEVEL WhatsApp Chat Parser
========================================================

This parser is ROBUST - it handles:
✓ Multiple date formats (DD/MM/YYYY, MM/DD/YYYY)
✓ 12-hour (AM/PM) and 24-hour time formats
✓ Multi-line messages
✓ System messages (no sender)
✓ Corrupted/invalid lines (skips them, doesn't crash)
✓ Data validation and quality checks

Author: Data Analytics Project
Purpose: Portfolio-ready WhatsApp chat analysis
"""

import pandas as pd
import re
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')


class WhatsAppParser:
    """
    Robust WhatsApp chat parser with multiple format support.
    
    Key Features:
    - Tries multiple date/time patterns automatically
    - Handles multi-line messages correctly
    - Validates data quality
    - Provides detailed parsing statistics
    """
    
    def __init__(self):
        """Initialize parser with multiple regex patterns."""
        
        # Pattern 1: DD/MM/YYYY, HH:MM AM/PM - Sender: Message
        # Example: "25/12/2024, 10:45 PM - Arjun: Hello everyone!"
        self.pattern1 = re.compile(
            r'(\d{1,2}/\d{1,2}/\d{2,4}),\s+(\d{1,2}:\d{2}\s*[APap][Mm])\s*-\s*([^:]+):\s*(.*)'
        )
        
        # Pattern 2: DD/MM/YYYY, HH:MM - Sender: Message (24-hour format)
        # Example: "25/12/2024, 22:45 - Arjun: Hello everyone!"
        self.pattern2 = re.compile(
            r'(\d{1,2}/\d{1,2}/\d{2,4}),\s+(\d{1,2}:\d{2})\s*-\s*([^:]+):\s*(.*)'
        )
        
        # Pattern 3: MM/DD/YYYY, HH:MM AM/PM - Sender: Message (US format)
        # Example: "12/25/2024, 10:45 PM - Arjun: Hello everyone!"
        self.pattern3 = re.compile(
            r'(\d{1,2}/\d{1,2}/\d{2,4}),\s+(\d{1,2}:\d{2}\s*[APap][Mm])\s*-\s*([^:]+):\s*(.*)'
        )
        
        # Pattern 4: System messages (no sender)
        # Example: "25/12/2024, 10:45 PM - Messages and calls are end-to-end encrypted"
        self.system_pattern = re.compile(
            r'(\d{1,2}/\d{1,2}/\d{2,4}),\s+(\d{1,2}:\d{2}(?:\s*[APap][Mm])?)\s*-\s*(.+)'
        )
        
        # Date format patterns to try
        self.date_formats = [
            "%d/%m/%Y, %I:%M %p",  # 25/12/2024, 10:45 PM
            "%d/%m/%y, %I:%M %p",  # 25/12/24, 10:45 PM
            "%d/%m/%Y, %H:%M",     # 25/12/2024, 22:45 (24-hour)
            "%d/%m/%y, %H:%M",     # 25/12/24, 22:45
            "%m/%d/%Y, %I:%M %p",  # 12/25/2024, 10:45 PM (US format)
            "%m/%d/%y, %I:%M %p",  # 12/25/24, 10:45 PM
            "%m/%d/%Y, %H:%M",     # 12/25/2024, 22:45
            "%m/%d/%y, %H:%M",     # 12/25/24, 22:45
        ]
        
        # Keywords that indicate system messages
        self.system_keywords = [
            'messages and calls are end-to-end encrypted',
            'added', 'removed', 'left', 'changed',
            'created group', 'security code changed',
            'you were added', 'joined using',
        ]
        
        # Statistics tracking
        self.stats = {
            'total_lines': 0,
            'parsed_messages': 0,
            'multiline_additions': 0,
            'system_messages': 0,
            'failed_lines': 0,
            'date_parse_failures': 0,
        }
    
    def _try_parse_datetime(self, date_str: str, time_str: str) -> Optional[datetime]:
        """
        Try to parse date and time using multiple formats.
        
        Args:
            date_str: Date part (e.g., "25/12/2024")
            time_str: Time part (e.g., "10:45 PM" or "22:45")
        
        Returns:
            datetime object if successful, None if all formats fail
        """
        combined = f"{date_str}, {time_str}"
        
        for fmt in self.date_formats:
            try:
                return datetime.strptime(combined, fmt)
            except ValueError:
                continue
        
        self.stats['date_parse_failures'] += 1
        return None
    
    def _is_system_message(self, text: str) -> bool:
        """Check if message is a system notification."""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.system_keywords)
    
    def _parse_line(self, line: str) -> Optional[Dict]:
        """
        Parse a single line using multiple patterns.
        
        Returns:
            Dictionary with parsed data, or None if line cannot be parsed
        """
        line = line.strip()
        if not line:
            return None
        
        # Try pattern 1: DD/MM/YYYY, HH:MM AM/PM - Sender: Message
        match = self.pattern1.match(line)
        if match:
            date_str, time_str, sender, message = match.groups()
            return {
                'date_str': date_str,
                'time_str': time_str,
                'sender': sender.strip(),
                'message': message.strip(),
                'is_system': False
            }
        
        # Try pattern 2: DD/MM/YYYY, HH:MM - Sender: Message (24-hour)
        match = self.pattern2.match(line)
        if match:
            date_str, time_str, sender, message = match.groups()
            return {
                'date_str': date_str,
                'time_str': time_str,
                'sender': sender.strip(),
                'message': message.strip(),
                'is_system': False
            }
        
        # Try pattern 3: System message (no sender)
        match = self.system_pattern.match(line)
        if match:
            date_str, time_str, content = match.groups()
            if self._is_system_message(content):
                return {
                    'date_str': date_str,
                    'time_str': time_str,
                    'sender': 'SYSTEM',
                    'message': content.strip(),
                    'is_system': True
                }
        
        return None
    
    def parse(self, filename: str = "chat.txt") -> pd.DataFrame:
        """
        Parse WhatsApp chat file and return cleaned DataFrame.
        
        Args:
            filename: Path to chat file
        
        Returns:
            pandas DataFrame with columns:
            - DateTime: Parsed timestamp
            - Date: Date only
            - Time: Time only
            - Hour: Hour of day (0-23)
            - DayName: Day of week
            - Month: Month name
            - Week: Week number
            - Sender: Message sender
            - Message: Message content
            - Is_System: Boolean flag for system messages
            - Msg_Length: Character count
            - Word_Count: Word count
        """
        print("=" * 60)
        print("🔍 ROBUST WHATSAPP PARSER - STARTING")
        print("=" * 60)
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except FileNotFoundError:
            print(f"❌ ERROR: File '{filename}' not found!")
            return pd.DataFrame()
        except UnicodeDecodeError:
            # Try alternative encoding
            try:
                with open(filename, 'r', encoding='latin-1') as f:
                    lines = f.readlines()
                print("⚠️  Used latin-1 encoding (file had special characters)")
            except Exception as e:
                print(f"❌ ERROR: Cannot read file: {e}")
                return pd.DataFrame()
        
        self.stats['total_lines'] = len(lines)
        print(f"📄 Read {len(lines)} lines from file")
        print()
        
        messages = []
        current_message = None
        
        # Parse each line
        for i, line in enumerate(lines):
            parsed = self._parse_line(line)
            
            if parsed:
                # This is a new message
                if current_message:
                    # Save previous message
                    messages.append(current_message)
                    self.stats['parsed_messages'] += 1
                
                current_message = parsed
                
            elif current_message and line.strip():
                # This is a continuation of previous message (multi-line)
                current_message['message'] += " " + line.strip()
                self.stats['multiline_additions'] += 1
            
            else:
                # Failed to parse and not a continuation
                self.stats['failed_lines'] += 1
        
        # Don't forget the last message
        if current_message:
            messages.append(current_message)
            self.stats['parsed_messages'] += 1
        
        print(f"✅ Parsed {self.stats['parsed_messages']} messages")
        print(f"   - Multi-line additions: {self.stats['multiline_additions']}")
        print(f"   - Failed lines: {self.stats['failed_lines']}")
        print()
        
        if not messages:
            print("❌ ERROR: No messages could be parsed!")
            print("   This usually means the date/time format is different.")
            print("   Please check the first few lines of your chat file.")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(messages)
        
        # Parse datetime
        print("⏱️  Parsing timestamps...")
        df['DateTime'] = df.apply(
            lambda row: self._try_parse_datetime(row['date_str'], row['time_str']),
            axis=1
        )
        
        # Remove rows with failed datetime parsing
        invalid_count = df['DateTime'].isna().sum()
        if invalid_count > 0:
            print(f"⚠️  Removed {invalid_count} messages with invalid timestamps")
            df = df.dropna(subset=['DateTime'])
        
        if df.empty:
            print("❌ ERROR: All messages had invalid timestamps!")
            return df
        
        # Extract time components
        df['Date'] = df['DateTime'].dt.date
        df['Time'] = df['DateTime'].dt.time
        df['Hour'] = df['DateTime'].dt.hour
        df['DayName'] = df['DateTime'].dt.day_name()
        df['Month'] = df['DateTime'].dt.month_name()
        df['Week'] = df['DateTime'].dt.isocalendar().week
        df['Year'] = df['DateTime'].dt.year
        
        # Count system messages
        self.stats['system_messages'] = df['is_system'].sum()
        
        # Message metrics
        df['Msg_Length'] = df['Message'].str.len()
        df['Word_Count'] = df['Message'].str.split().str.len()
        
        # Clean column names
        df = df.rename(columns={'is_system': 'Is_System'})
        
        # Sort by datetime
        df = df.sort_values('DateTime').reset_index(drop=True)
        
        # Print statistics
        print()
        print("=" * 60)
        print("📊 PARSING STATISTICS")
        print("=" * 60)
        print(f"✅ Successfully parsed: {len(df)} messages")
        print(f"👥 Unique senders: {df[~df['Is_System']]['Sender'].nunique()}")
        print(f"📅 Date range: {df['Date'].min()} to {df['Date'].max()}")
        print(f"🤖 System messages: {self.stats['system_messages']}")
        print(f"⚠️  Date parse failures: {self.stats['date_parse_failures']}")
        print()
        
        # Data quality report
        print("=" * 60)
        print("🔍 DATA QUALITY REPORT")
        print("=" * 60)
        
        # Missing values
        missing = df.isnull().sum()
        if missing.any():
            print("⚠️  Missing values detected:")
            for col, count in missing[missing > 0].items():
                print(f"   {col}: {count} missing ({count/len(df)*100:.1f}%)")
        else:
            print("✅ No missing values")
        
        # Message length distribution
        print(f"\n📏 Message Length Statistics:")
        print(f"   Min: {df['Msg_Length'].min()} characters")
        print(f"   Max: {df['Msg_Length'].max()} characters")
        print(f"   Average: {df['Msg_Length'].mean():.1f} characters")
        print(f"   Median: {df['Msg_Length'].median():.1f} characters")
        
        # Active members
        print(f"\n👥 Top 5 Most Active Members:")
        top_members = df[~df['Is_System']].groupby('Sender').size().sort_values(ascending=False).head(5)
        for rank, (sender, count) in enumerate(top_members.items(), 1):
            percentage = count / len(df) * 100
            print(f"   {rank}. {sender}: {count} messages ({percentage:.1f}%)")
        
        print()
        print("=" * 60)
        print("✅ PARSING COMPLETE - READY FOR ANALYSIS")
        print("=" * 60)
        print()
        
        return df


# ═══════════════════════════════════════════════════════════════
# TEST FUNCTION
# ═══════════════════════════════════════════════════════════════

def test_parser():
    """Test the parser with generated chat data."""
    parser = WhatsAppParser()
    df = parser.parse("chat.txt")
    
    if not df.empty:
        print("🎯 Sample Messages (first 10 rows):")
        print()
        display_cols = ['DateTime', 'Sender', 'Message', 'Word_Count']
        print(df[display_cols].head(10).to_string(index=False))
        print()
        
        # Save to CSV for inspection
        output_file = "parsed_chat_data.csv"
        df.to_csv(output_file, index=False)
        print(f"💾 Full parsed data saved to: {output_file}")
        
        return df
    else:
        print("❌ Parsing failed!")
        return None


if __name__ == "__main__":
    # Run the parser
    df = test_parser()
