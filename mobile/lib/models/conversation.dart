import 'message.dart';

class Conversation {
  final String id;
  final String title;
  final DateTime createdAt;
  final DateTime updatedAt;
  final List<Message>? messages;
  final String? lastMessage;
  final int? userId;

  Conversation({
    required this.id,
    required this.title,
    required this.createdAt,
    required this.updatedAt,
    this.messages,
    this.lastMessage,
    this.userId,
  });

  // JSON serialization
  factory Conversation.fromJson(Map<String, dynamic> json) {
    List<Message>? parsedMessages;
    if (json['messages'] != null) {
      try {
        final messagesList = json['messages'] as List;
        parsedMessages = messagesList.map((msg) {
          return Message.fromJson(msg as Map<String, dynamic>);
        }).toList();
      } catch (e) {
        parsedMessages = null;
      }
    }
    
    return Conversation(
      id: json['conversation_id'] as String? ?? json['id'] as String,
      title: json['title'] as String,
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
      messages: parsedMessages,
      lastMessage: json['last_message'] as String?,
      userId: json['user_id'] as int?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'conversation_id': id,
      'title': title,
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt.toIso8601String(),
      'messages': messages?.map((msg) => msg.toJson()).toList(),
      'last_message': lastMessage,
      'user_id': userId,
    };
  }

  // Helper methods
  int get messageCount => messages?.length ?? 0;
  bool get hasMessages => messageCount > 0;

  Message? get latestMessage {
    if (messages == null || messages!.isEmpty) return null;
    return messages!.last;
  }

  // Get conversation preview text
  String get previewText {
    if (lastMessage != null && lastMessage!.isNotEmpty) {
      return lastMessage!.length > 100
          ? '${lastMessage!.substring(0, 100)}...'
          : lastMessage!;
    }

    final latest = latestMessage;
    if (latest != null) {
      return latest.content.length > 100
          ? '${latest.content.substring(0, 100)}...'
          : latest.content;
    }

    return 'No messages yet';
  }

  // Get formatted time
  String get formattedTime {
    final now = DateTime.now();
    final difference = now.difference(updatedAt);

    if (difference.inDays == 0) {
      return '${updatedAt.hour.toString().padLeft(2, '0')}:${updatedAt.minute.toString().padLeft(2, '0')}';
    } else if (difference.inDays == 1) {
      return 'Yesterday';
    } else if (difference.inDays < 7) {
      return '${difference.inDays}d ago';
    } else {
      return '${updatedAt.month}/${updatedAt.day}/${updatedAt.year}';
    }
  }

  // Copy with method
  Conversation copyWith({
    String? id,
    String? title,
    DateTime? createdAt,
    DateTime? updatedAt,
    List<Message>? messages,
    String? lastMessage,
    int? userId,
  }) {
    return Conversation(
      id: id ?? this.id,
      title: title ?? this.title,
      createdAt: createdAt ?? this.createdAt,
      updatedAt: updatedAt ?? this.updatedAt,
      messages: messages ?? this.messages,
      lastMessage: lastMessage ?? this.lastMessage,
      userId: userId ?? this.userId,
    );
  }

  @override
  String toString() {
    return 'Conversation(id: $id, title: $title, messages: $messageCount)';
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is Conversation &&
        other.id == id &&
        other.title == title &&
        other.updatedAt == updatedAt;
  }

  @override
  int get hashCode => id.hashCode ^ title.hashCode ^ updatedAt.hashCode;
}