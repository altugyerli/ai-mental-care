import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/report_provider.dart';
import '../../utils/app_theme.dart';
import '../../widgets/glass_card.dart';
import '../../widgets/gradient_background.dart';

class WeeklyReportScreen extends StatefulWidget {
  const WeeklyReportScreen({super.key});

  @override
  State<WeeklyReportScreen> createState() => _WeeklyReportScreenState();
}

class _WeeklyReportScreenState extends State<WeeklyReportScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ReportProvider>().fetchReports();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      extendBodyBehindAppBar: true,
      appBar: AppBar(
        title: const Text('Haftalık Ruh Sağlığı Raporu'),
        backgroundColor: Colors.transparent,
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_rounded),
            onPressed: () => context.read<ReportProvider>().fetchReports(),
          ),
        ],
      ),
      body: GradientBackground(
        useDarkGradient: false,
        child: SafeArea(
          child: Consumer<ReportProvider>(
            builder: (context, provider, child) {
              if (provider.status == ReportStatus.loading && provider.reports.isEmpty) {
                return const Center(child: CircularProgressIndicator());
              }

              if (provider.status == ReportStatus.error && provider.reports.isEmpty) {
                return _buildErrorState(provider.errorMessage ?? 'Bir hata oluştu');
              }

              if (provider.reports.isEmpty) {
                return _buildEmptyState();
              }

              return SingleChildScrollView(
                padding: const EdgeInsets.all(AppTheme.spacingL),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    if (provider.latestReport != null)
                      _buildLatestReportCard(context, provider.latestReport!),
                    const SizedBox(height: 24),
                    _buildSectionTitle('Önceki Raporlar'),
                    const SizedBox(height: 16),
                    _buildPastReportsList(provider.reports),
                  ],
                ),
              );
            },
          ),
        ),
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: GlassCard(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.description_outlined, size: 64, color: AppTheme.primaryColor),
            const SizedBox(height: 16),
            const Text(
              'Henüz raporunuz yok',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            const Text(
              'Rapor oluşturabilmek için en az 7 günlük ruh hali verisi gereklidir.',
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.black54),
            ),
            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: () => context.read<ReportProvider>().generateNewReport(),
              child: const Text('Şimdi Üretmeyi Dene'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildErrorState(String message) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Text(message, style: const TextStyle(color: Colors.white)),
          const SizedBox(height: 16),
          ElevatedButton(
            onPressed: () => context.read<ReportProvider>().fetchReports(),
            child: const Text('Tekrar Dene'),
          ),
        ],
      ),
    );
  }

  Widget _buildLatestReportCard(BuildContext context, Map<String, dynamic> report) {
    return GlassCard(
      padding: const EdgeInsets.all(AppTheme.spacingL),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text(
                'Bu Haftanın Özeti',
                style: TextStyle(
                  fontSize: 20,
                  fontWeight: FontWeight.bold,
                  color: AppTheme.primaryColor,
                ),
              ),
              _buildMoodBadge(report['dominant_mood'] ?? 'nötr'),
            ],
          ),
          const SizedBox(height: 16),
          Text(
            report['summary'] ?? '',
            style: const TextStyle(
              fontSize: 15,
              height: 1.5,
              color: Colors.black87,
            ),
          ),
          const SizedBox(height: 24),
          _buildBulletPoints('Kilit Başarılar', 
            List<String>.from(report['key_achievements'] ?? []), AppTheme.successColor),
          const SizedBox(height: 16),
          _buildBulletPoints('Risk Faktörleri', 
            List<String>.from(report['risk_factors'] ?? []), AppTheme.warningColor),
          const SizedBox(height: 16),
          _buildBulletPoints('AI Tavsiyeleri', 
            List<String>.from(report['advice_points'] ?? []), AppTheme.secondaryColor),
        ],
      ),
    );
  }

  Widget _buildMoodBadge(String mood) {
    final color = AppTheme.getMoodColor(mood);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Text(
        mood.substring(0, 1).toUpperCase() + mood.substring(1),
        style: TextStyle(
          color: color,
          fontWeight: FontWeight.bold,
          fontSize: 12,
        ),
      ),
    );
  }

  Widget _buildSectionTitle(String title) {
    return Text(
      title,
      style: const TextStyle(
        fontSize: 18,
        fontWeight: FontWeight.bold,
        color: Colors.white,
      ),
    );
  }

  Widget _buildBulletPoints(String title, List<String> points, Color color) {
    if (points.isEmpty) return const SizedBox.shrink();
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title,
          style: TextStyle(
            fontSize: 14,
            fontWeight: FontWeight.bold,
            color: color,
            letterSpacing: 1.1,
          ),
        ),
        const SizedBox(height: 8),
        ...points.map((p) => Padding(
          padding: const EdgeInsets.only(bottom: 4),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Icon(Icons.circle, size: 6, color: color.withOpacity(0.5)),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  p,
                  style: const TextStyle(fontSize: 14, color: Colors.black54),
                ),
              ),
            ],
          ),
        )),
      ],
    );
  }

  Widget _buildPastReportsList(List<Map<String, dynamic>> reports) {
    if (reports.length <= 1) return const Center(child: Text('Henüz geçmiş rapor yok.', style: TextStyle(color: Colors.white70)));
    
    return ListView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      itemCount: reports.length - 1,
      itemBuilder: (context, index) {
        final report = reports[index + 1];
        final date = DateTime.parse(report['created_at']);
        
        return Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: GlassCard(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            child: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: AppTheme.primaryColor.withOpacity(0.1),
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(Icons.description_outlined, color: AppTheme.primaryColor),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Haftalık Rapor - ${date.day}/${date.month}/${date.year}',
                        style: const TextStyle(fontWeight: FontWeight.bold),
                      ),
                      Text(
                        report['dominant_mood'] ?? '',
                        style: const TextStyle(fontSize: 12, color: Colors.black54),
                      ),
                    ],
                  ),
                ),
                const Icon(Icons.chevron_right, color: Colors.grey),
              ],
            ),
          ),
        );
      },
    );
  }
}
