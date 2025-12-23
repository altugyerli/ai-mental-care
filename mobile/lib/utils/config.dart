import 'package:flutter_dotenv/flutter_dotenv.dart';

class Config {
  static String get apiBaseUrl => dotenv.env['API_BASE_URL'] ?? 'http://10.0.2.2:8000/api/v1';
  static String get appName => dotenv.env['APP_NAME'] ?? 'AI Mental Health Chatbot';
  static String get appVersion => dotenv.env['APP_VERSION'] ?? '1.0.0';

  // API Endpoints
  static String get authEndpoint => '$apiBaseUrl/auth';
  static String get chatEndpoint => '$apiBaseUrl/chat';

  // Auth endpoints
  static String get loginUrl => '$authEndpoint/token';
  static String get registerUrl => '$authEndpoint/register';
  static String get userInfoUrl => '$authEndpoint/me';

  // Chat endpoints
  static String get sendMessageUrl => '$chatEndpoint/';
  static String conversationsUrl(String? conversationId) =>
      conversationId != null ? '$chatEndpoint/conversations/$conversationId' : '$chatEndpoint/conversations';
}
