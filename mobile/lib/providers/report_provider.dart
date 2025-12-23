import 'package:flutter/material.dart';
import '../services/api_service.dart';
import 'dart:developer' as developer;

enum ReportStatus { initial, loading, loaded, error }

class ReportProvider with ChangeNotifier {
  final ApiService _apiService;
  
  List<Map<String, dynamic>> _reports = [];
  Map<String, dynamic>? _latestReport;
  ReportStatus _status = ReportStatus.initial;
  String? _errorMessage;

  ReportProvider(this._apiService);

  List<Map<String, dynamic>> get reports => _reports;
  Map<String, dynamic>? get latestReport => _latestReport;
  ReportStatus get status => _status;
  String? get errorMessage => _errorMessage;

  Future<void> fetchReports() async {
    _status = ReportStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      final response = await _apiService.getList('/reports/weekly');
      _reports = List<Map<String, dynamic>>.from(response);
      if (_reports.isNotEmpty) {
        _latestReport = _reports.first;
      }
      _status = ReportStatus.loaded;
    } catch (e) {
      developer.log('Error fetching reports: $e');
      _status = ReportStatus.error;
      _errorMessage = 'Raporlar yüklenirken bir hata oluştu.';
    } finally {
      notifyListeners();
    }
  }

  Future<void> generateNewReport() async {
    _status = ReportStatus.loading;
    notifyListeners();

    try {
      final response = await _apiService.post('/reports/generate', {});
      if (response != null) {
        _latestReport = Map<String, dynamic>.from(response);
        await fetchReports(); // Refresh the list
      }
      _status = ReportStatus.loaded;
    } catch (e) {
      developer.log('Error generating report: $e');
      _status = ReportStatus.error;
      _errorMessage = 'Yeni rapor üretilirken veri yetersiz olabilir (son 7 gün).';
    } finally {
      notifyListeners();
    }
  }
}
