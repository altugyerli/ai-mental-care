import 'package:flutter/material.dart';
import '../utils/app_theme.dart';

/// Small mood indicator badge
class MoodIndicator extends StatelessWidget {
  final String? mood;
  final String? trend;
  final bool showLabel;
  final double size;

  const MoodIndicator({
    super.key,
    this.mood,
    this.trend,
    this.showLabel = true,
    this.size = 24,
  });

  @override
  Widget build(BuildContext context) {
    final color = AppTheme.getMoodColor(mood);
    final icon = AppTheme.getMoodIcon(mood);
    
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          width: size,
          height: size,
          decoration: BoxDecoration(
            color: color.withOpacity(0.2),
            shape: BoxShape.circle,
            border: Border.all(color: color.withOpacity(0.5), width: 1.5),
          ),
          child: Icon(
            icon,
            size: size * 0.6,
            color: color,
          ),
        ),
        if (showLabel && mood != null) ...[
          const SizedBox(width: 6),
          Text(
            _getMoodLabel(),
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.w500,
              color: color,
            ),
          ),
        ],
        if (trend != null) ...[
          const SizedBox(width: 4),
          Icon(
            _getTrendIcon(),
            size: 14,
            color: _getTrendColor(),
          ),
        ],
      ],
    );
  }
  
  String _getMoodLabel() {
    switch (mood?.toLowerCase()) {
      case 'pozitif':
      case 'positive':
        return 'Pozitif';
      case 'negatif':
      case 'negative':
        return 'Negatif';
      case 'karışık':
      case 'mixed':
        return 'Karışık';
      default:
        return 'Nötr';
    }
  }
  
  IconData _getTrendIcon() {
    switch (trend?.toLowerCase()) {
      case 'iyileşiyor':
      case 'improving':
        return Icons.trending_up_rounded;
      case 'kötüleşiyor':
      case 'declining':
        return Icons.trending_down_rounded;
      default:
        return Icons.trending_flat_rounded;
    }
  }
  
  Color _getTrendColor() {
    switch (trend?.toLowerCase()) {
      case 'iyileşiyor':
      case 'improving':
        return AppTheme.moodPositive;
      case 'kötüleşiyor':
      case 'declining':
        return AppTheme.moodNegative;
      default:
        return AppTheme.moodNeutral;
    }
  }
}

/// Detailed mood badge for messages
class MoodBadge extends StatelessWidget {
  final Map<String, dynamic>? emotionalState;
  final bool compact;

  const MoodBadge({
    super.key,
    this.emotionalState,
    this.compact = false,
  });

  @override
  Widget build(BuildContext context) {
    if (emotionalState == null) return const SizedBox.shrink();
    
    final mood = emotionalState!['overall_mood'] as String?;
    final trend = emotionalState!['mood_trend'] as String?;
    final summary = emotionalState!['emotional_summary'] as String?;
    final supportLevel = emotionalState!['support_level'] as String?;
    
    final moodColor = AppTheme.getMoodColor(mood);
    final supportColor = AppTheme.getSupportColor(supportLevel);
    
    if (compact) {
      return Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        decoration: BoxDecoration(
          color: moodColor.withOpacity(0.1),
          borderRadius: BorderRadius.circular(AppTheme.radiusSmall),
          border: Border.all(color: moodColor.withOpacity(0.3)),
        ),
        child: MoodIndicator(mood: mood, trend: trend, size: 18),
      );
    }
    
    return Container(
      margin: const EdgeInsets.only(left: 48, top: 8, right: 12),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            moodColor.withOpacity(0.1),
            moodColor.withOpacity(0.05),
          ],
        ),
        borderRadius: BorderRadius.circular(AppTheme.radiusMedium),
        border: Border.all(color: supportColor.withOpacity(0.4), width: 1.5),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              MoodIndicator(mood: mood, trend: trend, size: 20),
              const Spacer(),
              if (supportLevel != null)
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                  decoration: BoxDecoration(
                    color: supportColor.withOpacity(0.2),
                    borderRadius: BorderRadius.circular(AppTheme.radiusSmall),
                  ),
                  child: Text(
                    supportLevel,
                    style: TextStyle(
                      fontSize: 10,
                      fontWeight: FontWeight.w600,
                      color: supportColor,
                    ),
                  ),
                ),
            ],
          ),
          if (summary != null && summary.isNotEmpty) ...[
            const SizedBox(height: 8),
            Text(
              summary,
              style: TextStyle(
                fontSize: 12,
                color: Colors.grey[700],
                height: 1.4,
              ),
            ),
          ],
        ],
      ),
    );
  }
}
