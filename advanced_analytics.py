"""
advanced_analytics.py - INDUSTRY-LEVEL Analytics Features
==========================================================

This module contains advanced analytics features used in real companies:
1. Engagement Analysis (who initiates, who responds, response times)
2. Conversation Patterns (bursts, threads, peak detection)
3. Message Behavior (length, emoji usage, word diversity)
4. Anomaly Detection (unusual activity, sentiment shifts)
5. Topic Extraction (what the group talks about most)

These features transform your project from "tutorial" to "portfolio-ready".

Author: Data Analytics Project
Purpose: Industry-grade WhatsApp analytics
"""

import pandas as pd
import numpy as np
from datetime import timedelta
from collections import Counter
import re
import emoji
from scipy import stats
from sklearn.feature_extraction.text import TfidfVectorizer
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')


# ═══════════════════════════════════════════════════════════════
# FEATURE 1: ENGAGEMENT ANALYSIS
# ═══════════════════════════════════════════════════════════════

class EngagementAnalyzer:
    """
    Analyze member engagement patterns.
    
    Metrics:
    - Conversation initiation rate (who starts new conversations)
    - Response rate (who responds to others)
    - Response time (how fast people reply)
    - Active vs passive users
    """
    
    @staticmethod
    def detect_conversation_starters(df: pd.DataFrame, gap_threshold_minutes: int = 120) -> pd.DataFrame:
        """
        Identify who starts conversations.
        
        A "conversation starter" is a message sent after a gap of inactivity.
        
        Args:
            df: DataFrame with messages
            gap_threshold_minutes: Minutes of silence before considering new conversation
        
        Returns:
            DataFrame with conversation starter statistics
        """
        df = df.sort_values('DateTime').copy()
        
        # Calculate time gaps between messages
        df['Time_Gap'] = df['DateTime'].diff()
        df['Gap_Minutes'] = df['Time_Gap'].dt.total_seconds() / 60
        
        # Mark conversation starters (first message or after long gap)
        df['Is_Conversation_Starter'] = (
            (df['Gap_Minutes'] > gap_threshold_minutes) | 
            (df['Gap_Minutes'].isna())
        )
        
        # Count starters per member
        starters = df[df['Is_Conversation_Starter'] & ~df['Is_System']].groupby('Sender').size()
        total_messages = df[~df['Is_System']].groupby('Sender').size()
        
        result = pd.DataFrame({
            'Conversation_Starters': starters,
            'Total_Messages': total_messages,
            'Starter_Rate': (starters / total_messages * 100).round(2)
        }).sort_values('Starter_Rate', ascending=False)
        
        return result
    
    @staticmethod
    def calculate_response_times(df: pd.DataFrame, max_gap_minutes: int = 30) -> pd.DataFrame:
        """
        Calculate average response time for each member.
        
        Response time = time between when someone sends a message and this member replies.
        
        Args:
            df: DataFrame with messages
            max_gap_minutes: Maximum gap to consider as "response" (not new conversation)
        
        Returns:
            DataFrame with response time statistics
        """
        df = df.sort_values('DateTime').copy()
        
        response_times = []
        
        for i in range(1, len(df)):
            current = df.iloc[i]
            previous = df.iloc[i-1]
            
            # Skip if system message
            if current['Is_System'] or previous['Is_System']:
                continue
            
            # Skip if same sender (not a response)
            if current['Sender'] == previous['Sender']:
                continue
            
            # Calculate time gap
            time_diff = (current['DateTime'] - previous['DateTime']).total_seconds() / 60
            
            # Only count as response if within max_gap
            if time_diff <= max_gap_minutes:
                response_times.append({
                    'Sender': current['Sender'],
                    'Response_Time_Minutes': time_diff
                })
        
        if not response_times:
            return pd.DataFrame()
        
        response_df = pd.DataFrame(response_times)
        
        result = response_df.groupby('Sender').agg({
            'Response_Time_Minutes': ['mean', 'median', 'count']
        }).round(2)
        
        result.columns = ['Avg_Response_Time_Min', 'Median_Response_Time_Min', 'Response_Count']
        
        return result.sort_values('Avg_Response_Time_Min')
    
    @staticmethod
    def classify_engagement_types(df: pd.DataFrame) -> pd.DataFrame:
        """
        Classify members into engagement types:
        - Initiators: Start conversations frequently
        - Responders: Reply quickly but don't start
        - Lurkers: Read but rarely participate (ghost members)
        - Balanced: Mix of starting and responding
        
        Returns:
            DataFrame with engagement classification
        """
        # Get starter rates
        starters = EngagementAnalyzer.detect_conversation_starters(df)
        
        # Get response times
        response_times = EngagementAnalyzer.calculate_response_times(df)
        
        # Get total message counts
        message_counts = df[~df['Is_System']].groupby('Sender').size()
        total_messages = message_counts.sum()
        
        # Combine metrics
        engagement = pd.DataFrame({
            'Message_Count': message_counts,
            'Participation_Pct': (message_counts / total_messages * 100).round(2),
            'Starter_Rate': starters['Starter_Rate'] if not starters.empty else 0,
            'Avg_Response_Time': response_times['Avg_Response_Time_Min'] if not response_times.empty else 0
        }).fillna(0)
        
        # Classification logic
        def classify(row):
            if row['Participation_Pct'] < 2:
                return 'Lurker'
            elif row['Starter_Rate'] > 20:
                return 'Initiator'
            elif row['Avg_Response_Time'] < 5 and row['Starter_Rate'] < 10:
                return 'Responder'
            else:
                return 'Balanced'
        
        engagement['Engagement_Type'] = engagement.apply(classify, axis=1)
        
        return engagement.sort_values('Message_Count', ascending=False)


# ═══════════════════════════════════════════════════════════════
# FEATURE 2: CONVERSATION PATTERNS
# ═══════════════════════════════════════════════════════════════

class ConversationPatternAnalyzer:
    """
    Analyze conversation flow and patterns.
    
    Features:
    - Message bursts (sudden spike in activity)
    - Peak detection (most active periods)
    - Conversation length distribution
    - Activity trends over time
    """
    
    @staticmethod
    def detect_message_bursts(df: pd.DataFrame, window_minutes: int = 10, threshold: int = 20) -> pd.DataFrame:
        """
        Detect message bursts (sudden spikes in activity).
        
        A burst = unusually high number of messages in a short time window.
        
        Args:
            df: DataFrame with messages
            window_minutes: Time window to check
            threshold: Minimum messages in window to count as burst
        
        Returns:
            DataFrame with detected bursts
        """
        df = df.sort_values('DateTime').copy()
        
        # Rolling window message count
        df['Window_Count'] = df.rolling(
            window=f'{window_minutes}T',
            on='DateTime'
        )['Sender'].count()
        
        # Identify bursts
        bursts = df[df['Window_Count'] >= threshold].copy()
        bursts['Burst_Intensity'] = bursts['Window_Count']
        
        return bursts[['DateTime', 'Sender', 'Message', 'Burst_Intensity']].head(20)
    
    @staticmethod
    def analyze_daily_patterns(df: pd.DataFrame) -> Dict:
        """
        Analyze daily messaging patterns.
        
        Returns:
            Dictionary with pattern statistics
        """
        daily = df[~df['Is_System']].groupby('Date').agg({
            'Message': 'count',
            'Sentiment_Compound': 'mean'
        }).rename(columns={'Message': 'Message_Count', 'Sentiment_Compound': 'Avg_Sentiment'})
        
        return {
            'avg_messages_per_day': daily['Message_Count'].mean(),
            'std_messages_per_day': daily['Message_Count'].std(),
            'max_messages_day': daily['Message_Count'].max(),
            'min_messages_day': daily['Message_Count'].min(),
            'most_active_day': daily['Message_Count'].idxmax(),
            'least_active_day': daily['Message_Count'].idxmin(),
        }
    
    @staticmethod
    def detect_activity_trends(df: pd.DataFrame) -> pd.DataFrame:
        """
        Detect if group activity is increasing, decreasing, or stable.
        
        Uses linear regression on weekly message counts.
        
        Returns:
            DataFrame with trend analysis
        """
        weekly = df[~df['Is_System']].groupby('Week').size().reset_index(name='Message_Count')
        
        if len(weekly) < 3:
            return pd.DataFrame({'Trend': ['Insufficient data']})
        
        # Linear regression
        x = np.arange(len(weekly))
        y = weekly['Message_Count'].values
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        
        # Determine trend
        if p_value > 0.05:
            trend = "Stable (no significant trend)"
        elif slope > 0:
            trend = f"Increasing ({slope:.2f} messages/week)"
        else:
            trend = f"Decreasing ({slope:.2f} messages/week)"
        
        return pd.DataFrame({
            'Trend': [trend],
            'Slope': [slope],
            'R_Squared': [r_value**2],
            'P_Value': [p_value]
        })


# ═══════════════════════════════════════════════════════════════
# FEATURE 3: MESSAGE BEHAVIOR ANALYSIS
# ═══════════════════════════════════════════════════════════════

class MessageBehaviorAnalyzer:
    """
    Analyze how members write messages.
    
    Features:
    - Message length patterns
    - Emoji usage statistics
    - Word diversity (vocabulary richness)
    - Writing style characteristics
    """
    
    @staticmethod
    def analyze_emoji_usage(df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze emoji usage per member.
        
        Returns:
            DataFrame with emoji statistics
        """
        def extract_emojis(text):
            if pd.isna(text):
                return []
            return [char for char in text if char in emoji.EMOJI_DATA]
        
        df['Emojis'] = df['Message'].apply(extract_emojis)
        df['Emoji_Count'] = df['Emojis'].apply(len)
        
        emoji_stats = df[~df['Is_System']].groupby('Sender').agg({
            'Emoji_Count': ['sum', 'mean'],
            'Message': 'count'
        })
        
        emoji_stats.columns = ['Total_Emojis', 'Avg_Emojis_Per_Msg', 'Total_Messages']
        emoji_stats['Emoji_Usage_Rate'] = (
            emoji_stats['Total_Emojis'] / emoji_stats['Total_Messages'] * 100
        ).round(2)
        
        return emoji_stats.sort_values('Emoji_Usage_Rate', ascending=False)
    
    @staticmethod
    def calculate_word_diversity(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate vocabulary richness per member.
        
        Word diversity = unique words / total words
        Higher = more diverse vocabulary
        
        Returns:
            DataFrame with diversity metrics
        """
        def get_words(text):
            if pd.isna(text):
                return []
            # Extract words (alphanumeric only)
            words = re.findall(r'\b[a-zA-Z]{2,}\b', str(text).lower())
            return words
        
        member_stats = []
        
        for sender in df[~df['Is_System']]['Sender'].unique():
            member_df = df[df['Sender'] == sender]
            
            # Get all words for this member
            all_words = []
            for msg in member_df['Message']:
                all_words.extend(get_words(msg))
            
            if not all_words:
                continue
            
            unique_words = len(set(all_words))
            total_words = len(all_words)
            diversity_score = unique_words / total_words if total_words > 0 else 0
            
            member_stats.append({
                'Sender': sender,
                'Unique_Words': unique_words,
                'Total_Words': total_words,
                'Diversity_Score': round(diversity_score, 3),
                'Message_Count': len(member_df)
            })
        
        return pd.DataFrame(member_stats).sort_values('Diversity_Score', ascending=False)
    
    @staticmethod
    def analyze_message_length_patterns(df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze message length patterns per member.
        
        Returns:
            DataFrame with length statistics
        """
        length_stats = df[~df['Is_System']].groupby('Sender').agg({
            'Msg_Length': ['mean', 'median', 'std', 'max'],
            'Word_Count': ['mean', 'median'],
            'Message': 'count'
        }).round(2)
        
        length_stats.columns = [
            'Avg_Chars', 'Median_Chars', 'StdDev_Chars', 'Max_Chars',
            'Avg_Words', 'Median_Words', 'Message_Count'
        ]
        
        # Classify message style
        def classify_style(row):
            if row['Avg_Words'] < 3:
                return 'Brief'
            elif row['Avg_Words'] < 10:
                return 'Moderate'
            else:
                return 'Detailed'
        
        length_stats['Message_Style'] = length_stats.apply(classify_style, axis=1)
        
        return length_stats.sort_values('Avg_Words', ascending=False)


# ═══════════════════════════════════════════════════════════════
# FEATURE 4: ANOMALY DETECTION
# ═══════════════════════════════════════════════════════════════

class AnomalyDetector:
    """
    Detect unusual patterns in chat activity.
    
    Uses statistical methods to find:
    - Unusual activity spikes
    - Sentiment anomalies
    - Behavioral shifts
    """
    
    @staticmethod
    def detect_activity_anomalies(df: pd.DataFrame, threshold_std: float = 2.0) -> pd.DataFrame:
        """
        Detect days with unusually high or low activity.
        
        Uses Z-score method: |Z| > threshold = anomaly
        
        Args:
            df: DataFrame with messages
            threshold_std: Number of standard deviations for anomaly
        
        Returns:
            DataFrame with detected anomalies
        """
        daily = df[~df['Is_System']].groupby('Date').size().reset_index(name='Message_Count')
        
        # Calculate Z-scores
        mean = daily['Message_Count'].mean()
        std = daily['Message_Count'].std()
        daily['Z_Score'] = (daily['Message_Count'] - mean) / std
        
        # Mark anomalies
        daily['Is_Anomaly'] = np.abs(daily['Z_Score']) > threshold_std
        daily['Anomaly_Type'] = daily['Z_Score'].apply(
            lambda z: 'High Activity' if z > threshold_std 
            else ('Low Activity' if z < -threshold_std else 'Normal')
        )
        
        anomalies = daily[daily['Is_Anomaly']].sort_values('Z_Score', ascending=False)
        
        return anomalies[['Date', 'Message_Count', 'Z_Score', 'Anomaly_Type']]
    
    @staticmethod
    def detect_sentiment_shifts(df: pd.DataFrame, window_days: int = 7) -> pd.DataFrame:
        """
        Detect sudden shifts in group sentiment.
        
        Args:
            df: DataFrame with messages
            window_days: Rolling window for sentiment calculation
        
        Returns:
            DataFrame with detected sentiment shifts
        """
        daily = df[~df['Is_System']].groupby('Date').agg({
            'Sentiment_Compound': 'mean'
        }).reset_index()
        
        # Calculate rolling mean and std
        daily['Rolling_Mean'] = daily['Sentiment_Compound'].rolling(window=window_days).mean()
        daily['Rolling_Std'] = daily['Sentiment_Compound'].rolling(window=window_days).std()
        
        # Detect shifts (deviation from rolling mean)
        daily['Deviation'] = (daily['Sentiment_Compound'] - daily['Rolling_Mean']) / daily['Rolling_Std']
        daily['Is_Shift'] = np.abs(daily['Deviation']) > 2.0
        
        shifts = daily[daily['Is_Shift']].copy()
        shifts['Shift_Type'] = shifts['Deviation'].apply(
            lambda d: 'Sudden Positive Shift' if d > 0 else 'Sudden Negative Shift'
        )
        
        return shifts[['Date', 'Sentiment_Compound', 'Rolling_Mean', 'Deviation', 'Shift_Type']]


# ═══════════════════════════════════════════════════════════════
# FEATURE 5: TOPIC EXTRACTION
# ═══════════════════════════════════════════════════════════════

class TopicExtractor:
    """
    Extract main topics discussed in the group.
    
    Uses TF-IDF (Term Frequency - Inverse Document Frequency)
    to find important words and phrases.
    """
    
    @staticmethod
    def extract_top_topics(df: pd.DataFrame, n_topics: int = 10) -> List[Tuple[str, float]]:
        """
        Extract most important words/topics from messages.
        
        TF-IDF finds words that are:
        - Frequent in messages (TF = Term Frequency)
        - Rare across all messages (IDF = Inverse Document Frequency)
        
        This filters out common words like "ok", "yeah" and finds meaningful topics.
        
        Args:
            df: DataFrame with messages
            n_topics: Number of top topics to return
        
        Returns:
            List of (topic, score) tuples
        """
        # Combine all messages
        messages = df[~df['Is_System']]['Message'].astype(str).tolist()
        
        # TF-IDF vectorization
        vectorizer = TfidfVectorizer(
            max_features=100,
            stop_words='english',
            ngram_range=(1, 2),  # Single words and 2-word phrases
            min_df=2,  # Word must appear in at least 2 messages
        )
        
        try:
            tfidf_matrix = vectorizer.fit_transform(messages)
            feature_names = vectorizer.get_feature_names_out()
            
            # Calculate average TF-IDF score per word
            avg_scores = np.mean(tfidf_matrix.toarray(), axis=0)
            
            # Get top topics
            top_indices = avg_scores.argsort()[-n_topics:][::-1]
            top_topics = [(feature_names[i], avg_scores[i]) for i in top_indices]
            
            return top_topics
        except:
            return []
    
    @staticmethod
    def get_topics_per_member(df: pd.DataFrame, n_topics: int = 5) -> Dict:
        """
        Extract top topics for each member.
        
        Returns:
            Dictionary mapping sender to their top topics
        """
        member_topics = {}
        
        for sender in df[~df['Is_System']]['Sender'].unique():
            member_df = df[df['Sender'] == sender]
            if len(member_df) < 5:  # Skip members with too few messages
                continue
            
            topics = TopicExtractor.extract_top_topics(member_df, n_topics)
            member_topics[sender] = topics
        
        return member_topics


# ═══════════════════════════════════════════════════════════════
# MAIN ANALYTICS RUNNER
# ═══════════════════════════════════════════════════════════════

def run_complete_analytics(df: pd.DataFrame) -> Dict:
    """
    Run all advanced analytics on the dataset.
    
    Args:
        df: Parsed and sentiment-analyzed DataFrame
    
    Returns:
        Dictionary with all analytics results
    """
    print("=" * 60)
    print("🚀 INDUSTRY-LEVEL ANALYTICS - STARTING")
    print("=" * 60)
    print()
    
    results = {}
    
    # 1. Engagement Analysis
    print("📊 [1/5] Engagement Analysis...")
    engagement = EngagementAnalyzer.classify_engagement_types(df)
    results['engagement'] = engagement
    print(f"   ✓ Classified {len(engagement)} members")
    
    # 2. Conversation Patterns
    print("📊 [2/5] Conversation Pattern Analysis...")
    patterns = ConversationPatternAnalyzer.analyze_daily_patterns(df)
    results['patterns'] = patterns
    print(f"   ✓ Detected patterns: {patterns['avg_messages_per_day']:.1f} msgs/day avg")
    
    # 3. Message Behavior
    print("📊 [3/5] Message Behavior Analysis...")
    behavior = MessageBehaviorAnalyzer.analyze_message_length_patterns(df)
    results['behavior'] = behavior
    print(f"   ✓ Analyzed writing styles for {len(behavior)} members")
    
    # 4. Anomaly Detection
    print("📊 [4/5] Anomaly Detection...")
    anomalies = AnomalyDetector.detect_activity_anomalies(df)
    results['anomalies'] = anomalies
    print(f"   ✓ Detected {len(anomalies)} anomalous days")
    
    # 5. Topic Extraction
    print("📊 [5/5] Topic Extraction...")
    topics = TopicExtractor.extract_top_topics(df, n_topics=15)
    results['topics'] = topics
    print(f"   ✓ Extracted {len(topics)} main topics")
    
    print()
    print("=" * 60)
    print("✅ ANALYTICS COMPLETE")
    print("=" * 60)
    print()
    
    return results


# ═══════════════════════════════════════════════════════════════
# TEST FUNCTION
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Load data
    try:
        df = pd.read_csv("chat_with_sentiment.csv")
        df['DateTime'] = pd.to_datetime(df['DateTime'])
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Run analytics
        results = run_complete_analytics(df)
        
        # Display results
        print("=" * 60)
        print("📊 KEY INSIGHTS")
        print("=" * 60)
        print()
        
        print("👥 ENGAGEMENT TYPES:")
        print(results['engagement']['Engagement_Type'].value_counts())
        print()
        
        print("🔥 TOP 10 TOPICS DISCUSSED:")
        for topic, score in results['topics'][:10]:
            print(f"   {topic:30} {score:.4f}")
        print()
        
        print("⚠️  DETECTED ANOMALIES:")
        if not results['anomalies'].empty:
            print(results['anomalies'].head())
        else:
            print("   No anomalies detected")
        
    except FileNotFoundError:
        print("❌ Error: chat_with_sentiment.csv not found")
        print("   Run: python sentiment_analyzer.py first")
