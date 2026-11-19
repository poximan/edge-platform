package servicoop.android.credentials;

import java.net.URI;

public final class BrokerCredentials {
    private final URI uri;
    private final String username;
    private final String password;

    public BrokerCredentials(String endpoint, String username, String password) {
        uri = URI.create(endpoint.trim());
        if (!"ssl".equals(uri.getScheme()) || uri.getHost() == null
                || uri.getPort() < 1 || uri.getPort() > 65535
                || uri.getRawUserInfo() != null || uri.getRawQuery() != null
                || uri.getRawFragment() != null || !uri.getRawPath().isEmpty()
                || username.trim().isEmpty() || password.isEmpty()) {
            throw new IllegalArgumentException("invalid_broker_credentials");
        }
        this.username = username.trim();
        this.password = password;
    }

    public String getBrokerUri() { return uri.toASCIIString(); }
    public String getHost() { return uri.getHost(); }
    public int getPort() { return uri.getPort(); }
    public String getUsername() { return username; }
    public String getPassword() { return password; }
}
