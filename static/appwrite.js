// src/appwrite.js
import { Client, Account, OAuthProvider } from 'medicalequipment/static/appwrite'

const client = new Client()
client
  .setEndpoint('https://cloud.appwrite.io/v1')// The Appwrite API endpoint
  .setProject('67ba25e1003d5786d1a5');

const account = new Account(client);
 export {account, client};

