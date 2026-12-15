#include "messages.h"
#include "sensors.h"
#include <algorithm>

MessageBuffer Request_Sensor_Depth_Handler(Message msg){
    Message nmsg = {.id = MSG_RESP_SENSOR_DEPTH};
    nmsg.sensorDepthResponse.sensor_depth = Sensor::count();
    MessageBuffer buffer = {nmsg};
    buffer.count = 1;
    return buffer;
}


MessageBuffer Response_Sensor_Data_Handler(Message msg){
    // We dont really need to listen to this response on the Node
    // as the node doesnt *really* need to know how many sensors the
    // other nodes have, but it can be usefull if we decide to use it
    // esp on the Request_Sensor_data_handler
    return MessageBuffer_Empty();
}

MessageBuffer Request_Sensor_Data_Handler(Message msg){
    uint8_t depth = std::min((uint8_t)msg.requestSensorData.sensor_depth, Sensor::count());
    //FML how am I gonna do this??
    MessageBuffer buffer = {0};
    buffer.count = depth;
    for(int i = 0; i < depth; i++){
        buffer.messages[i].sensorDataResponse = Sensor::sensors[i]->getData();
        buffer.messages[i].id = MSG_RESP_SENSOR_DATA;
    }
    
    return buffer;
}

MessageBuffer Request_Sensor_Data_Stream_Header_Handler(Message msg){
    
    return MessageBuffer_Empty();
}

MessageBuffer Response_Sensor_Data_Stream_Header_Handler(Message msg){
    
    // TODO :: IMPLEMENT THE DATASTREAM
    // SPECIAL CASE :: OTHER NODE'S DATASTREAM
    // THE SENSOR DATA STREAM RESPONSE HEADER WILL HAVE A LENGTH
    // WE NEED TO LISTEN TO THE HEADERS AND APPEND THAT TO OUR WAIT TIME

    return MessageBuffer_Empty();
}

MessageBuffer Response_Sensor_Data_Stream_Data_Handler(Message msg){
    return MessageBuffer_Empty();
}
