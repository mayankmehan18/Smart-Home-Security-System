// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract SmartHomeSecurity {
    struct Device {
        string deviceID;
        string deviceType;
        address owner;
    }

    mapping(string => Device) public registeredDevices;

    event DeviceRegistered(string deviceID, string deviceType, address owner);

    function registerDevice(string memory _deviceID, string memory _deviceType) public {
        require(bytes(_deviceID).length > 0, "Device ID cannot be empty");
        require(bytes(_deviceType).length > 0, "Device Type cannot be empty");
        require(registeredDevices[_deviceID].owner == address(0), "Device already registered");

        registeredDevices[_deviceID] = Device(_deviceID, _deviceType, msg.sender);
        emit DeviceRegistered(_deviceID, _deviceType, msg.sender);
    }

    function getDeviceOwner(string memory _deviceID) public view returns (address) {
        return registeredDevices[_deviceID].owner;
    }
}
