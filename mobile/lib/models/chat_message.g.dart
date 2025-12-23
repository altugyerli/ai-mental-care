// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'chat_message.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ChatMessage _$ChatMessageFromJson(Map<String, dynamic> json) => ChatMessage(
  role: $enumDecode(_$MessageRoleEnumMap, json['role']),
  content: json['content'] as String,
  timestamp: json['timestamp'] as String?,
);

Map<String, dynamic> _$ChatMessageToJson(ChatMessage instance) =>
    <String, dynamic>{
      'role': _$MessageRoleEnumMap[instance.role]!,
      'content': instance.content,
      'timestamp': instance.timestamp,
    };

const _$MessageRoleEnumMap = {
  MessageRole.user: 'user',
  MessageRole.assistant: 'assistant',
};

SentimentAnalysis _$SentimentAnalysisFromJson(Map<String, dynamic> json) =>
    SentimentAnalysis(
      overallSentiment: json['overallSentiment'] as String,
      detectedEmotions: (json['detectedEmotions'] as List<dynamic>?)
          ?.map((e) => e as String)
          .toList(),
      confidence: (json['confidence'] as num?)?.toDouble(),
      crisisIndicators: json['crisisIndicators'] as bool?,
      suggestedApproach: json['suggestedApproach'] as Map<String, dynamic>?,
      responseDetails: json['responseDetails'] as Map<String, dynamic>?,
      analysisMethod: json['analysisMethod'] as String?,
    );

Map<String, dynamic> _$SentimentAnalysisToJson(SentimentAnalysis instance) =>
    <String, dynamic>{
      'overallSentiment': instance.overallSentiment,
      'detectedEmotions': instance.detectedEmotions,
      'confidence': instance.confidence,
      'crisisIndicators': instance.crisisIndicators,
      'suggestedApproach': instance.suggestedApproach,
      'responseDetails': instance.responseDetails,
      'analysisMethod': instance.analysisMethod,
    };

ChatResponse _$ChatResponseFromJson(Map<String, dynamic> json) => ChatResponse(
  message: ChatMessage.fromJson(json['message'] as Map<String, dynamic>),
  conversationId: json['conversationId'] as String,
  suggestions: (json['suggestions'] as List<dynamic>?)
      ?.map((e) => e as String)
      .toList(),
  sentimentAnalysis: json['sentimentAnalysis'] == null
      ? null
      : SentimentAnalysis.fromJson(
          json['sentimentAnalysis'] as Map<String, dynamic>,
        ),
);

Map<String, dynamic> _$ChatResponseToJson(ChatResponse instance) =>
    <String, dynamic>{
      'message': instance.message,
      'conversationId': instance.conversationId,
      'suggestions': instance.suggestions,
      'sentimentAnalysis': instance.sentimentAnalysis,
    };
