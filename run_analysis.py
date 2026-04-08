"""
run_analysis.py - MAIN ENTRY POINT
===================================

This is the single file you run to execute the entire analysis pipeline.

It orchestrates:
1. Data generation (if no real chat)
2. Parsing
3. Sentiment analysis
4. Advanced analytics
5. Visualization preparation

Usage:
    python run_analysis.py --mode synthetic    # Generate synthetic data
    python run_analysis.py --mode real         # Use real chat.txt
    python run_analysis.py --help              # Show all options

Author: Data Analytics Project
"""

import argparse
import sys
from pathlib import Path
import json

# Import our modules
sys.path.append(str(Path(__file__).parent))

import config
from synthetic_whatsapp_generator import generate_whatsapp_chat
from robust_parser import WhatsAppParser
from sentiment_analyzer import SocialMediaSentimentAnalyzer
from advanced_analytics import run_complete_analytics


def main():
    """Main execution function."""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='WhatsApp Group Analyzer')
    parser.add_argument(
        '--mode',
        choices=['synthetic', 'real'],
        default='synthetic',
        help='Data source: synthetic or real WhatsApp export'
    )
    parser.add_argument(
        '--skip-generation',
        action='store_true',
        help='Skip data generation (use existing chat.txt)'
    )
    parser.add_argument(
        '--output',
        default=str(config.SENTIMENT_CSV),
        help='Output file path for processed data'
    )
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("💬 WHATSAPP GROUP ANALYZER - INDUSTRY-LEVEL ANALYTICS")
    print("=" * 80)
    print()
    print(f"Mode: {args.mode}")
    print(f"Data directory: {config.DATA_DIR}")
    print(f"Output: {args.output}")
    print()
    
    # ═══════════════════════════════════════════════════════════
    # STEP 1: DATA PREPARATION
    # ═══════════════════════════════════════════════════════════
    
    if args.mode == 'synthetic' and not args.skip_generation:
        print("=" * 80)
        print("STEP 1: GENERATING SYNTHETIC DATA")
        print("=" * 80)
        print()
        
        generate_whatsapp_chat(
            num_messages=config.SYNTHETIC_MESSAGE_COUNT,
            duration_days=config.SYNTHETIC_DURATION_DAYS,
            output_file=str(config.CHAT_FILE)
        )
        print()
    
    elif args.mode == 'real':
        print("=" * 80)
        print("STEP 1: CHECKING FOR REAL DATA")
        print("=" * 80)
        print()
        
        if not config.CHAT_FILE.exists():
            print("❌ ERROR: chat.txt not found!")
            print()
            print("📝 To use real WhatsApp data:")
            print("   1. Export your WhatsApp group chat (without media)")
            print("   2. Save it as chat.txt in the data/ folder")
            print("   3. Run this script again")
            print()
            print("Or use --mode synthetic to generate test data")
            sys.exit(1)
        
        print(f"✅ Found chat.txt ({config.CHAT_FILE.stat().st_size / 1024:.1f} KB)")
        print()
    
    # ═══════════════════════════════════════════════════════════
    # STEP 2: PARSING
    # ═══════════════════════════════════════════════════════════
    
    print("=" * 80)
    print("STEP 2: PARSING CHAT DATA")
    print("=" * 80)
    print()
    
    parser = WhatsAppParser()
    df = parser.parse(str(config.CHAT_FILE))
    
    if df.empty:
        print("❌ ERROR: Parsing failed! No messages extracted.")
        sys.exit(1)
    
    # Save parsed data
    df.to_csv(config.PARSED_CSV, index=False)
    print(f"💾 Parsed data saved: {config.PARSED_CSV}")
    print()
    
    # ═══════════════════════════════════════════════════════════
    # STEP 3: SENTIMENT ANALYSIS
    # ═══════════════════════════════════════════════════════════
    
    print("=" * 80)
    print("STEP 3: SENTIMENT ANALYSIS (VADER)")
    print("=" * 80)
    print()
    
    sentiment_analyzer = SocialMediaSentimentAnalyzer()
    df = sentiment_analyzer.analyze_dataframe(df)
    
    # Save sentiment data
    df.to_csv(config.SENTIMENT_CSV, index=False)
    print(f"💾 Sentiment data saved: {config.SENTIMENT_CSV}")
    print()
    
    # ═══════════════════════════════════════════════════════════
    # STEP 4: ADVANCED ANALYTICS
    # ═══════════════════════════════════════════════════════════
    
    print("=" * 80)
    print("STEP 4: ADVANCED ANALYTICS")
    print("=" * 80)
    print()
    
    analytics_results = run_complete_analytics(df)
    
    # Save analytics results
    analytics_dict = {
        'engagement': analytics_results['engagement'].to_dict(),
        'patterns': analytics_results['patterns'],
        'anomalies': analytics_results['anomalies'].to_dict() if not analytics_results['anomalies'].empty else {},
        'topics': analytics_results['topics'],
    }
    
    with open(config.ANALYTICS_JSON, 'w') as f:
        json.dump(analytics_dict, f, indent=2, default=str)
    
    print(f"💾 Analytics results saved: {config.ANALYTICS_JSON}")
    print()
    
    # ═══════════════════════════════════════════════════════════
    # STEP 5: SUMMARY
    # ═══════════════════════════════════════════════════════════
    
    print("=" * 80)
    print("✅ ANALYSIS COMPLETE")
    print("=" * 80)
    print()
    print("📊 KEY STATISTICS:")
    print(f"   Total messages: {len(df):,}")
    print(f"   Unique members: {df[~df['Is_System']]['Sender'].nunique()}")
    print(f"   Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"   Average sentiment: {df['Sentiment_Compound'].mean():+.3f}")
    print()
    
    print("📁 OUTPUT FILES:")
    print(f"   1. Parsed data: {config.PARSED_CSV}")
    print(f"   2. Sentiment data: {config.SENTIMENT_CSV}")
    print(f"   3. Analytics results: {config.ANALYTICS_JSON}")
    print()
    
    print("🚀 NEXT STEPS:")
    print("   1. Run: streamlit run dashboard.py")
    print("   2. Open your browser to view the interactive dashboard")
    print("   3. Explore all the analytics and visualizations")
    print()
    print("=" * 80)
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
