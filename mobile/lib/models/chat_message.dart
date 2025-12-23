import 'package:json_annotation/json_annotation.dart';

part 'chat_message.g.dart';

enum MessageRole {
  @JsonValue('user')
  user,
  @JsonValue('assistant')
  assistant,
}

@JsonSerializable()
class ChatMessage {
  final MessageRole role;
  final String content;
  final String? timestamp;

  ChatMessage({
    required this.role,
    required this.content,
    this.timestamp,
  });

  factory ChatMessage.fromJson(Map<String, dynamic> json) =>
      _$ChatMessageFromJson(json);

  Map<String, dynamic> toJson() => _$ChatMessageToJson(this);

  @override
  String toString() {
    return 'ChatMessage{role: $role, content: ${content.substring(0, min(50, content.length))}..., timestamp: $timestamp}';
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is ChatMessage &&
        other.role == role &&
        other.content == content &&
        other.timestamp == timestamp;
  }

  @override
  int get hashCode => role.hashCode ^ content.hashCode ^ timestamp.hashCode;
}

@JsonSerializable()
class SentimentAnalysis {
  final String overallSentiment;
  final List<String>? detectedEmotions;
  final double? confidence;
  final bool? crisisIndicators;
  final Map<String, dynamic>? suggestedApproach;
  final Map<String, dynamic>? responseDetails;
  final String? analysisMethod;

  SentimentAnalysis({
    required this.overallSentiment,
    this.detectedEmotions,
    this.confidence,
    this.crisisIndicators,
    this.suggestedApproach,
    this.responseDetails,
    this.analysisMethod,
  });

  factory SentimentAnalysis.fromJson(Map<String, dynamic> json) =>
      _$SentimentAnalysisFromJson(json);

  Map<String, dynamic> toJson() => _$SentimentAnalysisToJson(this);

  @override
  String toString() {
    return 'SentimentAnalysis{overall: $overallSentiment, emotions: $detectedEmotions, confidence: $confidence, crisis: $crisisIndicators}';
  }
}

class ChatRequest {
  final String message;
  final String? conversationId;

  ChatRequest({
    required this.message,
    this.conversationId,
  });

  Map<String, dynamic> toJson() => {
        'message': message,
        if (conversationId != null) 'conversation_id': conversationId,
      };

  @override
  String toString() {
    return 'ChatRequest{message: ${message.substring(0, min(30, message.length))}..., conversationId: $conversationId}';
  }
}

@JsonSerializable()
class ChatResponse {
  final ChatMessage message;
  final String conversationId;
  final List<String>? suggestions;
  final SentimentAnalysis? sentimentAnalysis;

  ChatResponse({
    required this.message,
    required this.conversationId,
    this.suggestions,
    this.sentimentAnalysis,
  });

  factory ChatResponse.fromJson(Map<String, dynamic> json) =>
      _$ChatResponseFromJson(json);

  Map<String, dynamic> toJson() => _$ChatResponseToJson(this);

  @override
  String toString() {
    return 'ChatResponse{conversationId: $conversationId, suggestions: $suggestions, sentiment: $sentimentAnalysis}';
  }
}

int min(int a, int b) => a < b ? a : b;
