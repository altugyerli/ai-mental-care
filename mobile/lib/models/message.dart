class Message {
  final String id;
  final String role; // 'user' or 'assistant'
  final String content;
  final DateTime timestamp;
  final String? conversationId;
  final Map<String, dynamic>? emotionalState; // Emotional state for this message
  final String? thoughts; // AI's thought process

  Message({
    required this.id,
    required this.role,
    required this.content,
    required this.timestamp,
    this.conversationId,
    this.emotionalState,
    this.thoughts,
  });

  // JSON serialization
  factory Message.fromJson(Map<String, dynamic> json) {
    try {
      return Message(
        id: json['id'] as String? ?? 'msg_${DateTime.now().millisecondsSinceEpoch}',
        role: json['role'] as String,
        content: json['content'] as String,
        timestamp: DateTime.parse(json['timestamp'] as String),
        conversationId: json['conversation_id'] as String?,
        emotionalState: json['emotional_state'] as Map<String, dynamic>?,
        thoughts: json['thoughts'] as String?,
      );
    } catch (e, stackTrace) {
      print('Message.fromJson: ERROR parsing message: $e');
      print('Message.fromJson: Stack trace: $stackTrace');
      rethrow;
    }
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'role': role,
      'content': content,
      'timestamp': timestamp.toIso8601String(),
      'conversation_id': conversationId,
      'emotional_state': emotionalState,
      'thoughts': thoughts,
    };
  }

  // Helper methods
  bool get isUser => role == 'user';
  bool get isAssistant => role == 'assistant';

  // Copy with method
  Message copyWith({
    String? id,
    String? role,
    String? content,
    DateTime? timestamp,
    String? conversationId,
    Map<String, dynamic>? emotionalState,
    String? thoughts,
  }) {
    return Message(
      id: id ?? this.id,
      role: role ?? this.role,
      content: content ?? this.content,
      timestamp: timestamp ?? this.timestamp,
      conversationId: conversationId ?? this.conversationId,
      emotionalState: emotionalState ?? this.emotionalState,
      thoughts: thoughts ?? this.thoughts,
    );
  }

  @override
  String toString() {
    return 'Message(id: $id, role: $role, content: ${content.substring(0, min(50, content.length))}..., timestamp: $timestamp)';
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is Message &&
        other.id == id &&
        other.role == role &&
        other.content == content &&
        other.timestamp == timestamp;
  }

  @override
  int get hashCode => id.hashCode ^ role.hashCode ^ content.hashCode ^ timestamp.hashCode;

  int min(int a, int b) => a < b ? a : b;
}


