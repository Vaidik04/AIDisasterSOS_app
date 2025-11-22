import 'dart:io';
import 'package:dio/dio.dart';
import 'package:http_parser/http_parser.dart';

class SosService {
  final String baseUrl;
  final Dio _dio;

  SosService({required this.baseUrl}) : _dio = Dio(BaseOptions(baseUrl: baseUrl));

  Future<Map<String, dynamic>> sendSos({
    required String userId,
    required String message,
    required double latitude,
    required double longitude,
    String? voicePath,
    String? imagePath,
    String? videoPath,
  }) async {
    final formData = FormData.fromMap({
      'user_id': userId,
      'message': message,
      'latitude': latitude,
      'longitude': longitude,
    });

    if (voicePath != null) {
      formData.files.add(MapEntry(
        'voice',
        await MultipartFile.fromFile(voicePath, filename: 'voice.m4a'),
      ));
    }

    if (imagePath != null) {
      formData.files.add(MapEntry(
        'image',
        await MultipartFile.fromFile(imagePath, filename: 'image.jpg'),
      ));
    }

    if (videoPath != null) {
      formData.files.add(MapEntry(
        'video',
        await MultipartFile.fromFile(videoPath, filename: 'video.mp4'),
      ));
    }

    final response = await _dio.post('/api/sos/send', data: formData);
    return response.data as Map<String, dynamic>;
  }

  Future<List<dynamic>> getSosList({String? status, double? minPriority}) async {
    final queryParams = <String, dynamic>{};
    if (status != null) queryParams['status'] = status;
    if (minPriority != null) queryParams['min_priority'] = minPriority;

    final response = await _dio.get('/api/sos/list', queryParameters: queryParams);
    return (response.data as Map<String, dynamic>)['messages'] as List<dynamic>;
  }
}

