// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract CertificateRegistry {
    struct Certificate {
        string certHash;
        bool isRevoked;
        bool exists;
    }

    mapping(string => Certificate) public certificates; // certId => Certificate

    event CertificateIssued(string indexed certId, string certHash);
    event CertificateRevoked(string indexed certId);

    function issueCertificate(string memory _certId, string memory _certHash) public {
        require(!certificates[_certId].exists, "Certificate already exists");
        certificates[_certId] = Certificate(_certHash, false, true);
        emit CertificateIssued(_certId, _certHash);
    }

    function revokeCertificate(string memory _certId) public {
        require(certificates[_certId].exists, "Certificate does not exist");
        require(!certificates[_certId].isRevoked, "Certificate already revoked");
        certificates[_certId].isRevoked = true;
        emit CertificateRevoked(_certId);
    }

    function verifyCertificate(string memory _certId) public view returns (string memory, bool) {
        require(certificates[_certId].exists, "Certificate does not exist");
        return (certificates[_certId].certHash, certificates[_certId].isRevoked);
    }
}
