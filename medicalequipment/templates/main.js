import { account } from "./appwrite";
import {OAuthProvider} from "appwrite";




        async function handleLogin() {
        try {
            await account.createOAuth2Session(
                OAuthProvider.Google,
                'http://localhost:8000/medicalequipment/success',
                'http://localhost:8000/medicalequipment/fail'
            );
        } catch (error) {
            console.error("OAuth login failed:", error);
            }
        }

        export {handleLogin};