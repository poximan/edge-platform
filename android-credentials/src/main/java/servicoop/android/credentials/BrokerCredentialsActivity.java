package servicoop.android.credentials;

import android.app.Activity;
import android.os.Bundle;
import android.text.InputType;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

public final class BrokerCredentialsActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        setTitle(R.string.broker_credentials_title);
        BrokerCredentialsStore store = new BrokerCredentialsStore(this);
        LinearLayout form = new LinearLayout(this);
        form.setOrientation(LinearLayout.VERTICAL);
        int padding = Math.round(16 * getResources().getDisplayMetrics().density);
        form.setPadding(padding, padding, padding, padding);
        TextView hint = new TextView(this);
        hint.setText(R.string.broker_credentials_hint);
        form.addView(hint);
        EditText uri = field(form, R.string.broker_credentials_uri, InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        EditText user = field(form, R.string.broker_credentials_user, InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        EditText password = field(form, R.string.broker_credentials_password, InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        try {
            BrokerCredentials current = store.load();
            if (current != null) { uri.setText(current.getBrokerUri()); user.setText(current.getUsername()); }
        } catch (IllegalStateException error) {
            Toast.makeText(this, R.string.broker_credentials_unreadable, Toast.LENGTH_LONG).show();
        }
        Button save = new Button(this);
        save.setText(R.string.broker_credentials_save);
        save.setOnClickListener(view -> {
            try {
                store.save(new BrokerCredentials(uri.getText().toString(), user.getText().toString(), password.getText().toString()));
                password.getText().clear();
                setResult(RESULT_OK);
                finish();
            } catch (IllegalArgumentException | IllegalStateException error) {
                Toast.makeText(this, R.string.broker_credentials_error, Toast.LENGTH_LONG).show();
            }
        });
        form.addView(save);
        Button cancel = new Button(this);
        cancel.setText(R.string.broker_credentials_cancel);
        cancel.setOnClickListener(view -> finish());
        form.addView(cancel);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(form);
        setContentView(scroll);
    }

    private EditText field(LinearLayout form, int label, int inputType) {
        TextView title = new TextView(this);
        title.setText(label);
        form.addView(title);
        EditText field = new EditText(this);
        field.setInputType(inputType);
        field.setSingleLine(true);
        field.setSaveEnabled(false);
        field.setImportantForAutofill(android.view.View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS);
        form.addView(field);
        return field;
    }
}
