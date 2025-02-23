import {Client, Account} from "appwrite"

const client = new Client()
            .setEndpoint('https://cloud.appwrite.io/v1') // Your API Endpoint
            .setProject('67ba25e1003d5786d1a5');                 // Your project ID

        const account = new Account(client);

        export{account,client};