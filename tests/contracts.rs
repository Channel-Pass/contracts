use channelpass_contracts::demo::v1::{EchoRequest, PingResponse};
use prost::Message;

#[test]
fn generated_messages_keep_the_wire_contract() {
    let echo = EchoRequest {
        message: "hi".into(),
    };
    assert_eq!(echo.encode_to_vec(), b"\x0a\x02hi");
    let pong = PingResponse::decode(&b"\x0a\x04pong"[..]).unwrap();
    assert_eq!(pong.message, "pong");
}
