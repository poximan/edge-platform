package servicoop.android.credentials;

import android.content.Context;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.AtomicFile;
import android.util.Base64;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import org.json.JSONObject;

public final class BrokerCredentialsStore {
    private static final String ALIAS = "broker-credentials-v1";
    private final AtomicFile file;

    public BrokerCredentialsStore(Context context) {
        file = new AtomicFile(new File(context.getNoBackupFilesDir(), "broker-credentials.json"));
    }

    public BrokerCredentials load() {
        if (!file.getBaseFile().exists() && !new File(file.getBaseFile() + ".bak").exists()) return null;
        try {
            JSONObject envelope = new JSONObject(new String(file.readFully(), StandardCharsets.UTF_8));
            if (envelope.getInt("version") != 1) throw new IllegalStateException("invalid_version");
            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(Cipher.DECRYPT_MODE, key(false), new GCMParameterSpec(128,
                    Base64.decode(envelope.getString("iv"), Base64.NO_WRAP)));
            byte[] plaintext = cipher.doFinal(Base64.decode(envelope.getString("ciphertext"), Base64.NO_WRAP));
            JSONObject data = new JSONObject(new String(plaintext, StandardCharsets.UTF_8));
            return new BrokerCredentials(data.getString("uri"), data.getString("username"), data.getString("password"));
        } catch (Exception error) {
            throw new IllegalStateException("broker_credentials_unreadable");
        }
    }

    public BrokerCredentials require() {
        BrokerCredentials credentials = load();
        if (credentials == null) throw new IllegalStateException("broker_credentials_missing");
        return credentials;
    }

    public void save(BrokerCredentials credentials) {
        FileOutputStream output = null;
        try {
            JSONObject data = new JSONObject().put("uri", credentials.getBrokerUri())
                    .put("username", credentials.getUsername()).put("password", credentials.getPassword());
            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(Cipher.ENCRYPT_MODE, key(true));
            byte[] ciphertext = cipher.doFinal(data.toString().getBytes(StandardCharsets.UTF_8));
            JSONObject envelope = new JSONObject().put("version", 1)
                    .put("iv", Base64.encodeToString(cipher.getIV(), Base64.NO_WRAP))
                    .put("ciphertext", Base64.encodeToString(ciphertext, Base64.NO_WRAP));
            output = file.startWrite();
            output.write(envelope.toString().getBytes(StandardCharsets.UTF_8));
            file.finishWrite(output);
        } catch (Exception error) {
            if (output != null) file.failWrite(output);
            throw new IllegalStateException("broker_credentials_save_failed");
        }
    }

    private SecretKey key(boolean create) throws Exception {
        KeyStore store = KeyStore.getInstance("AndroidKeyStore");
        store.load(null);
        if (store.containsAlias(ALIAS)) return (SecretKey) store.getKey(ALIAS, null);
        if (!create) throw new IllegalStateException("broker_key_missing");
        KeyGenerator generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        generator.init(new KeyGenParameterSpec.Builder(ALIAS,
                KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setKeySize(256).build());
        return generator.generateKey();
    }
}
