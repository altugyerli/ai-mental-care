import 'message.dart';
import 'sentiment_analysis.dart';

class ChatResponse {
  final Message message;
  final String conversationId;
  final List<String>? suggestions;
  final SentimentAnalysis? sentimentAnalysis;
  final Map<String, dynamic>? overallEmotionalState;

  ChatResponse({
    required this.message,
    required this.conversationId,
    this.suggestions,
    this.sentimentAnalysis,
    this.overallEmotionalState,
  });

  // JSON serialization
  factory ChatResponse.fromJson(Map<String, dynamic> json) {
    // Handle null conversation_id gracefully
    final conversationId = json['conversation_id'] as String?;
    if (conversationId == null) {
      throw Exception('conversation_id is missing from response: ${json.toString()}');
    }
    
    return ChatResponse(
      message: Message.fromJson(json['message'] as Map<String, dynamic>),
      conversationId: conversationId,
      suggestions: json['suggestions'] != null
          ? List<String>.from(json['suggestions'])
          : null,
      sentimentAnalysis: json['sentiment_analysis'] != null
          ? SentimentAnalysis.fromJson(json['sentiment_analysis'])
          : null,
      overallEmotionalState: json['overall_emotional_state'] as Map<String, dynamic>?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'message': message.toJson(),
      'conversation_id': conversationId,
      'suggestions': suggestions,
      'sentiment_analysis': sentimentAnalysis?.toJson(),
      'overall_emotional_state': overallEmotionalState,
    };
  }

  // Helper methods
  bool get hasSuggestions => suggestions != null && suggestions!.isNotEmpty;
  bool get hasSentimentAnalysis => sentimentAnalysis != null;

  // Get primary suggestion
  String? get primarySuggestion => hasSuggestions ? suggestions!.first : null;

  @override
  String toString() {
    return 'ChatResponse(conversationId: $conversationId, hasSentiment: $hasSentimentAnalysis, suggestions: ${suggestions?.length ?? 0})';
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is ChatResponse &&
        other.message == message &&
        other.conversationId == conversationId;
  }

  @override
  int get hashCode => message.hashCode ^ conversationId.hashCode;
}



