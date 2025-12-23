class SentimentAnalysis {
  final String overallSentiment; // 'positive', 'negative', 'neutral'
  final List<String> detectedEmotions;
  final double confidence;
  final bool crisisIndicators;
  final Map<String, dynamic>? suggestedApproach;
  final String? analysisMethod;

  SentimentAnalysis({
    required this.overallSentiment,
    required this.detectedEmotions,
    required this.confidence,
    required this.crisisIndicators,
    this.suggestedApproach,
    this.analysisMethod,
  });

  // JSON serialization
  factory SentimentAnalysis.fromJson(Map<String, dynamic> json) {
    return SentimentAnalysis(
      overallSentiment: json['overall_sentiment'] as String? ?? 'neutral',
      detectedEmotions: List<String>.from(json['detected_emotions'] ?? []),
      confidence: (json['confidence'] as num?)?.toDouble() ?? 0.0,
      crisisIndicators: json['crisis_indicators'] as bool? ?? false,
      suggestedApproach: json['suggested_approach'] is Map 
          ? json['suggested_approach'] as Map<String, dynamic>
          : null,
      analysisMethod: json['analysis_method'] as String?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'overall_sentiment': overallSentiment,
      'detected_emotions': detectedEmotions,
      'confidence': confidence,
      'crisis_indicators': crisisIndicators,
      'suggested_approach': suggestedApproach,
      'analysis_method': analysisMethod,
    };
  }

  // Helper methods
  bool get isPositive => overallSentiment == 'positive';
  bool get isNegative => overallSentiment == 'negative';
  bool get isNeutral => overallSentiment == 'neutral';
  bool get hasCrisisIndicators => crisisIndicators;

  // Get primary emotion
  String? get primaryEmotion => detectedEmotions.isNotEmpty ? detectedEmotions.first : null;

  // Get emotion color (for UI)
  String get sentimentColor {
    switch (overallSentiment) {
      case 'positive':
        return '#4CAF50'; // Green
      case 'negative':
        return '#F44336'; // Red
      case 'neutral':
        return '#9E9E9E'; // Grey
      default:
        return '#9E9E9E';
    }
  }

  // Get emotion icon
  String get sentimentIcon {
    if (detectedEmotions.contains('happy')) return '😊';
    if (detectedEmotions.contains('sad')) return '😢';
    if (detectedEmotions.contains('anxious')) return '😰';
    if (detectedEmotions.contains('angry')) return '😠';
    if (detectedEmotions.contains('fearful')) return '😨';
    if (detectedEmotions.contains('lonely')) return '😔';
    if (detectedEmotions.contains('guilty')) return '😔';

    // Default based on sentiment
    switch (overallSentiment) {
      case 'positive':
        return '🙂';
      case 'negative':
        return '🙁';
      case 'neutral':
        return '😐';
      default:
        return '😐';
    }
  }

  @override
  String toString() {
    return 'SentimentAnalysis(sentiment: $overallSentiment, emotions: $detectedEmotions, confidence: $confidence, crisis: $crisisIndicators)';
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is SentimentAnalysis &&
        other.overallSentiment == overallSentiment &&
        other.confidence == confidence &&
        other.crisisIndicators == crisisIndicators;
  }

  @override
  int get hashCode => overallSentiment.hashCode ^ confidence.hashCode ^ crisisIndicators.hashCode;
}




