import 'package:nearby_connections/nearby_connections.dart';
import 'dart:typed_data';

class MeshService {
  final Nearby _nearby = Nearby();

  Future<void> startAdvertising() async {
    try {
      const String serviceId = 'com.disaster.sos';
      const Strategy strategy = Strategy.P2P_STAR;
      await _nearby.startAdvertising(
        serviceId,
        strategy,
        onConnectionInitiated: (id, info) {
          // Handle connection
        },
        onConnectionResult: (id, status) {
          // Handle result
        },
        onDisconnected: (id) {
          // Handle disconnect
        },
      );
    } catch (e) {
      print('Error starting advertising: $e');
    }
  }

  Future<void> startDiscovery() async {
    try {
      const String serviceId = 'com.disaster.sos';
      const Strategy strategy = Strategy.P2P_STAR;
      await _nearby.startDiscovery(
        serviceId,
        strategy,
        onEndpointFound: (id, info, name) {
          // Found nearby device
        },
        onEndpointLost: (id) {
          // Lost nearby device
        },
      );
    } catch (e) {
      print('Error starting discovery: $e');
    }
  }

  Future<void> sendMessage(String endpointId, String message) async {
    try {
      final Uint8List bytes = Uint8List.fromList(message.codeUnits);
      await _nearby.sendBytesPayload(endpointId, bytes);
    } catch (e) {
      print('Error sending message: $e');
    }
  }

  Future<void> stop() async {
    await _nearby.stopAdvertising();
    await _nearby.stopDiscovery();
  }
}
