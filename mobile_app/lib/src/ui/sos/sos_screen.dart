import 'dart:io';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:disaster_sos/src/services/sos_service.dart';
import 'package:disaster_sos/src/services/mesh_service.dart';
import 'package:disaster_sos/src/services/location_service.dart';
import 'package:record/record.dart';
import 'package:image_picker/image_picker.dart';
import 'package:path_provider/path_provider.dart';
import 'package:speech_to_text/speech_to_text.dart' as stt;

class SosScreen extends StatefulWidget {
  const SosScreen({super.key});

  @override
  State<SosScreen> createState() => _SosScreenState();
}

class _SosScreenState extends State<SosScreen> {
  final _messageController = TextEditingController();
  final _audioRecorder = AudioRecorder();
  final _speech = stt.SpeechToText();
  
  String? _voicePath;
  File? _imageFile;
  File? _videoFile;
  bool _isRecording = false;
  bool _isListening = false;
  String _transcribedText = '';
  double? _latitude;
  double? _longitude;
  bool _meshEnabled = false;
  bool _sending = false;

  @override
  void initState() {
    super.initState();
    _initializeLocation();
    _initializeSpeech();
  }

  Future<void> _initializeLocation() async {
    final locationService = context.read<LocationService>();
    try {
      final position = await locationService.getCurrentLocation();
      setState(() {
        _latitude = position.latitude;
        _longitude = position.longitude;
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Location error: $e')),
      );
    }
  }

  Future<void> _initializeSpeech() async {
    await _speech.initialize();
  }

  Future<void> _startRecording() async {
    try {
      if (await _audioRecorder.hasPermission()) {
        final dir = await getTemporaryDirectory();
        final path = '${dir.path}/sos_voice_${DateTime.now().millisecondsSinceEpoch}.m4a';
        await _audioRecorder.start(const RecordConfig(), path: path);
        setState(() {
          _isRecording = true;
          _voicePath = path;
        });
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Recording error: $e')),
      );
    }
  }

  Future<void> _stopRecording() async {
    final path = await _audioRecorder.stop();
    setState(() {
      _isRecording = false;
      _voicePath = path;
    });
  }

  Future<void> _startListening() async {
    setState(() {
      _isListening = true;
      _transcribedText = '';
    });

    await _speech.listen(
      onResult: (result) {
        setState(() {
          _transcribedText = result.recognizedWords;
          if (result.finalResult) {
            _messageController.text = _transcribedText;
            _isListening = false;
          }
        });
      },
      listenFor: const Duration(seconds: 30),
      pauseFor: const Duration(seconds: 3),
    );
  }

  Future<void> _stopListening() async {
    await _speech.stop();
    setState(() => _isListening = false);
  }

  Future<void> _pickImage() async {
    final picker = ImagePicker();
    final image = await picker.pickImage(source: ImageSource.camera);
    if (image != null) {
      setState(() => _imageFile = File(image.path));
    }
  }

  Future<void> _pickVideo() async {
    final picker = ImagePicker();
    final video = await picker.pickVideo(source: ImageSource.camera);
    if (video != null) {
      setState(() => _videoFile = File(video.path));
    }
  }

  Future<void> _toggleMesh() async {
    final meshService = context.read<MeshService>();
    if (_meshEnabled) {
      await meshService.stop();
    } else {
      await meshService.startAdvertising();
      await meshService.startDiscovery();
    }
    setState(() => _meshEnabled = !_meshEnabled);
  }

  Future<void> _sendSos() async {
    if (_messageController.text.isEmpty && _voicePath == null && _imageFile == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please enter a message or add media')),
      );
      return;
    }

    if (_latitude == null || _longitude == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Location not available')),
      );
      return;
    }

    setState(() => _sending = true);

    try {
      final sosService = context.read<SosService>();
      final userId = 'user_${DateTime.now().millisecondsSinceEpoch}';
      
      final result = await sosService.sendSos(
        userId: userId,
        message: _messageController.text,
        latitude: _latitude!,
        longitude: _longitude!,
        voicePath: _voicePath,
        imagePath: _imageFile?.path,
        videoPath: _videoFile?.path,
      );

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('SOS sent! Priority: ${(result['priority_score'] * 100).toStringAsFixed(0)}%'),
            backgroundColor: Colors.green,
          ),
        );
        
        // Reset form
        _messageController.clear();
        setState(() {
          _voicePath = null;
          _imageFile = null;
          _videoFile = null;
        });
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error sending SOS: $e')),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _sending = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Disaster SOS'),
        backgroundColor: Colors.red,
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Location display
            Card(
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Row(
                  children: [
                    const Icon(Icons.location_on, color: Colors.red),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        _latitude != null && _longitude != null
                            ? '📍 ${_latitude!.toStringAsFixed(6)}, ${_longitude!.toStringAsFixed(6)}'
                            : '📍 Getting location...',
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            
            // Message input
            TextField(
              controller: _messageController,
              decoration: const InputDecoration(
                labelText: 'SOS Message',
                hintText: 'Type your emergency message or use voice',
                border: OutlineInputBorder(),
              ),
              maxLines: 4,
            ),
            const SizedBox(height: 12),
            
            // Voice controls
            Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: _isListening ? _stopListening : _startListening,
                    icon: Icon(_isListening ? Icons.mic : Icons.mic_none),
                    label: Text(_isListening ? 'Listening...' : 'Voice Input'),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: _isRecording ? _stopRecording : _startRecording,
                    icon: Icon(_isRecording ? Icons.stop : Icons.fiber_manual_record),
                    label: Text(_isRecording ? 'Stop' : 'Record'),
                    style: OutlinedButton.styleFrom(
                      foregroundColor: _isRecording ? Colors.red : null,
                    ),
                  ),
                ),
              ],
            ),
            if (_voicePath != null)
              Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Chip(
                  label: const Text('Voice recorded'),
                  onDeleted: () => setState(() => _voicePath = null),
                ),
              ),
            const SizedBox(height: 12),
            
            // Media buttons
            Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: _pickImage,
                    icon: const Icon(Icons.camera_alt),
                    label: const Text('Photo'),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: _pickVideo,
                    icon: const Icon(Icons.videocam),
                    label: const Text('Video'),
                  ),
                ),
              ],
            ),
            if (_imageFile != null || _videoFile != null)
              Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Wrap(
                  spacing: 8,
                  children: [
                    if (_imageFile != null)
                      Chip(
                        label: const Text('Image selected'),
                        onDeleted: () => setState(() => _imageFile = null),
                      ),
                    if (_videoFile != null)
                      Chip(
                        label: const Text('Video selected'),
                        onDeleted: () => setState(() => _videoFile = null),
                      ),
                  ],
                ),
              ),
            const SizedBox(height: 16),
            
            // Mesh networking toggle
            SwitchListTile(
              title: const Text('Mesh Networking (Offline Mode)'),
              subtitle: const Text('Share SOS via Bluetooth/Wi-Fi Direct'),
              value: _meshEnabled,
              onChanged: (_) => _toggleMesh(),
            ),
            const SizedBox(height: 16),
            
            // Send SOS button
            FilledButton.icon(
              onPressed: _sending ? null : _sendSos,
              icon: _sending
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Icons.send),
              label: Text(_sending ? 'Sending...' : 'Send SOS'),
              style: FilledButton.styleFrom(
                backgroundColor: Colors.red,
                foregroundColor: Colors.white,
                padding: const EdgeInsets.symmetric(vertical: 16),
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    _messageController.dispose();
    _audioRecorder.dispose();
    _speech.stop();
    super.dispose();
  }
}

