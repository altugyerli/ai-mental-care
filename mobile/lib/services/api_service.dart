import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter_dotenv/flutter_dotenv.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal();

  static const int _timeoutSeconds = 120; // Increased for AI response time
  late final String _baseUrl;
  late final String _apiBaseUrl;
  String? _authToken;
  bool _isInitialized = false;

  // Initialize service
  Future<void> initialize() async {
    if (_isInitialized) return; // Already initialized

    await dotenv.load(fileName: 'env');
    _baseUrl = dotenv.get('BASE_URL', fallback: 'http://localhost:8000');
    _apiBaseUrl = dotenv.get('API_BASE_URL', fallback: 'http://localhost:8000/api/v1');
    _isInitialized = true;
  }

  // Set authentication token
  void setAuthToken(String token) {
    _authToken = token;
  }

  // Clear authentication token
  void clearAuthToken() {
    _authToken = null;
  }

  // Get default headers
  Map<String, String> get _headers {
    final headers = <String, String>{
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    };

    if (_authToken != null) {
      headers['Authorization'] = 'Bearer $_authToken';
    }

    return headers;
  }

  // GET request
  Future<Map<String, dynamic>> get(String endpoint) async {
    try {
      final url = Uri.parse('$_apiBaseUrl$endpoint');
      final response = await http.get(
        url,
        headers: _headers,
      ).timeout(const Duration(seconds: _timeoutSeconds));

      return _handleResponse(response);
    } catch (e) {
      throw _handleError(e);
    }
  }

  // GET request that returns a list
  Future<List<dynamic>> getList(String endpoint) async {
    try {
      final url = Uri.parse('$_apiBaseUrl$endpoint');
      final response = await http.get(
        url,
        headers: _headers,
      ).timeout(const Duration(seconds: _timeoutSeconds));

      return _handleListResponse(response);
    } catch (e) {
      throw _handleError(e);
    }
  }

  // POST request
  Future<Map<String, dynamic>> post(
    String endpoint,
    Map<String, dynamic>? data,
  ) async {
    try {
      final url = Uri.parse('$_apiBaseUrl$endpoint');
      final response = await http.post(
        url,
        headers: _headers,
        body: data != null ? jsonEncode(data) : null,
      ).timeout(const Duration(seconds: _timeoutSeconds));

      return _handleResponse(response);
    } catch (e) {
      throw _handleError(e);
    }
  }

  // POST request with form data
  Future<Map<String, dynamic>> postForm(
    String endpoint,
    Map<String, String> data,
  ) async {
    try {
      final url = Uri.parse('$_apiBaseUrl$endpoint');
      final response = await http.post(
        url,
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: data,
      ).timeout(const Duration(seconds: _timeoutSeconds));

      return _handleResponse(response);
    } catch (e) {
      throw _handleError(e);
    }
  }

  // PUT request
  Future<Map<String, dynamic>> put(
    String endpoint,
    Map<String, dynamic>? data,
  ) async {
    try {
      final url = Uri.parse('$_apiBaseUrl$endpoint');
      final response = await http.put(
        url,
        headers: _headers,
        body: data != null ? jsonEncode(data) : null,
      ).timeout(const Duration(seconds: _timeoutSeconds));

      return _handleResponse(response);
    } catch (e) {
      throw _handleError(e);
    }
  }

  // DELETE request
  Future<Map<String, dynamic>> delete(String endpoint) async {
    try {
      final url = Uri.parse('$_apiBaseUrl$endpoint');
      final response = await http.delete(
        url,
        headers: _headers,
      ).timeout(const Duration(seconds: _timeoutSeconds));

      return _handleResponse(response);
    } catch (e) {
      throw _handleError(e);
    }
  }

  // Handle HTTP response
  List<dynamic> _handleListResponse(http.Response response) {
    final statusCode = response.statusCode;
    final responseBody = response.body;

    if (statusCode >= 200 && statusCode < 300) {
      if (responseBody.isEmpty) {
        return [];
      }

      try {
        return jsonDecode(responseBody) as List<dynamic>;
      } catch (e) {
        throw ApiException(
          statusCode: statusCode,
          message: 'Invalid response format',
        );
      }
    } else {
      // Try to parse error response
      try {
        final errorData = jsonDecode(responseBody) as Map<String, dynamic>;
        throw ApiException(
          statusCode: statusCode,
          message: errorData['message'] ?? 'Unknown error',
          details: errorData,
        );
      } catch (e) {
        if (e is ApiException) rethrow;
        throw ApiException(
          statusCode: statusCode,
          message: 'HTTP $statusCode: ${response.reasonPhrase}',
        );
      }
    }
  }

  Map<String, dynamic> _handleResponse(http.Response response) {
    final statusCode = response.statusCode;
    final responseBody = response.body;

    if (statusCode >= 200 && statusCode < 300) {
      if (responseBody.isEmpty) {
        return {'success': true};
      }

      try {
        return jsonDecode(responseBody) as Map<String, dynamic>;
      } catch (e) {
        return {'success': true, 'data': responseBody};
      }
    } else {
      // Try to parse error response
      try {
        final errorData = jsonDecode(responseBody) as Map<String, dynamic>;
        throw ApiException(
          statusCode: statusCode,
          message: errorData['message'] ?? 'Unknown error',
          details: errorData,
        );
      } catch (e) {
        if (e is ApiException) rethrow;
        throw ApiException(
          statusCode: statusCode,
          message: 'HTTP $statusCode: ${response.reasonPhrase}',
        );
      }
    }
  }

  // Handle errors
  Exception _handleError(dynamic error) {
    if (error is ApiException) {
      return error;
    }

    // Network errors
    if (error.toString().contains('SocketException') ||
        error.toString().contains('Connection refused')) {
      return ApiException(
        statusCode: 0,
        message: 'Network connection error. Please check your internet connection.',
      );
    }

    // Timeout errors
    if (error.toString().contains('TimeoutException')) {
      return ApiException(
        statusCode: 408,
        message: 'Request timeout. Please try again.',
      );
    }

    // Other errors
    return ApiException(
      statusCode: 0,
      message: 'An unexpected error occurred: ${error.toString()}',
    );
  }

  // Health check
  Future<bool> healthCheck() async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/health'),
        headers: {'Accept': 'application/json'},
      ).timeout(const Duration(seconds: 10));

      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }
}

// Custom exception class
class ApiException implements Exception {
  final int statusCode;
  final String message;
  final Map<String, dynamic>? details;

  ApiException({
    required this.statusCode,
    required this.message,
    this.details,
  });

  @override
  String toString() {
    return 'ApiException: $statusCode - $message';
  }
}