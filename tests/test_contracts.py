import unittest

from channelpass_contracts.demo.v1 import demo_pb2, demo_pb2_grpc


class ContractsTest(unittest.TestCase):
    def test_generated_messages_keep_the_wire_contract(self):
        self.assertEqual(
            demo_pb2.EchoRequest(message="hi").SerializeToString(), b"\x0a\x02hi"
        )
        self.assertEqual(
            demo_pb2.PingResponse.FromString(b"\x0a\x04pong").message, "pong"
        )

    def test_generated_service_uses_the_expected_rpc_names(self):
        service = demo_pb2.DESCRIPTOR.services_by_name["DemoService"]

        self.assertEqual(service.full_name, "channelpass.demo.v1.DemoService")
        self.assertEqual([method.name for method in service.methods], ["Ping", "Echo"])

        self.assertTrue(callable(demo_pb2_grpc.DemoServiceStub))
