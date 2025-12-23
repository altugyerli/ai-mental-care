import 'package:flutter/material.dart';
import '../services/api_service.dart';
import 'dart:developer' as developer;

enum MoodStatus { initial, loading, loaded, error }

class MoodProvider with ChangeNotifier {
  final ApiService _apiService;
  
  Map<String, dynamic>? _analytics;
  List<Map<String, dynamic>> _history = [];
  MoodStatus _status = MoodStatus.initial;
  String? _errorMessage;

  MoodProvider(this._apiService);

  Map<String, dynamic>? get analytics => _analytics;
  List<Map<String, dynamic>> get history => _history;
  MoodStatus get status => _status;
  String? get errorMessage => _errorMessage;

  Future<void> fetchAnalytics({int days = 30}) async {
    _status = MoodStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      final response = await _apiService.get('/mood/analytics?days=$days');
      _analytics = Map<String, dynamic>.from(response);
      _status = MoodStatus.loaded;
    } catch (e) {
      developer.log('Error fetching analytics: $e');
      _status = MoodStatus.error;
      _errorMessage = 'Analiz verileri yüklenirken hata oluştu.';
    } finally {
      notifyListeners();
    }
  }

  Future<void> fetchHistory({int days = 30, int limit = 50}) async {
    _status = MoodStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      final response = await _apiService.get('/mood/history?days=$days&limit=$limit');
      if (response['history'] != null) {
        _history = List<Map<String, dynamic>>.from(response['history']);
      }
      _status = MoodStatus.loaded;
    } catch (e) {
      developer.log('Error fetching history: $e');
      _status = MoodStatus.error;
      _errorMessage = 'Geçmiş verileri yüklenirken hata oluştu.';
    } finally {
      notifyListeners();
    }
  }

  Future<void> loadAll({int days = 30}) async {
    _status = MoodStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      // Fetch both analytics and history
      final analyticsResponse = await _apiService.get('/mood/analytics?days=$days');
      final historyResponse = await _apiService.get('/mood/history?days=$days&limit=50');
      
      _analytics = Map<String, dynamic>.from(analyticsResponse);
      if (historyResponse['history'] != null) {
        _history = List<Map<String, dynamic>>.from(historyResponse['history']);
      }
      _status = MoodStatus.loaded;
    } catch (e) {
      developer.log('Error loading mood data: $e');
      _status = MoodStatus.error;
      _errorMessage = 'Veri yüklenirken hata oluştu.';
    } finally {
      notifyListeners();
    }
  }
}
