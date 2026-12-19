package com.eliasabdu.fieldresponse;

import android.app.Activity;
import android.os.Bundle;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.TextView;

import java.text.DateFormat;
import java.util.Date;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {
    private final ExecutorService databaseExecutor = Executors.newSingleThreadExecutor();
    private ResponseDatabase database;
    private LinearLayout reportList;
    private EditText descriptionInput;
    private EditText locationInput;
    private Spinner categorySpinner;
    private Spinner prioritySpinner;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        database = ResponseDatabase.getInstance(this);

        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(32, 32, 32, 32);
        scroll.addView(root);

        TextView heading = new TextView(this);
        heading.setText("Field Response Reports");
        heading.setTextSize(24);
        root.addView(heading);

        TextView notice = new TextView(this);
        notice.setText("Offline field log. Do not record unnecessary personal or medical details.");
        root.addView(notice);

        categorySpinner = spinner(new String[]{"Infrastructure", "Water", "Food", "Shelter", "Safety", "Other"});
        root.addView(categorySpinner);

        prioritySpinner = spinner(new String[]{"Low", "Normal", "High", "Urgent"});
        root.addView(prioritySpinner);

        locationInput = new EditText(this);
        locationInput.setHint("Location / area description");
        root.addView(locationInput);

        descriptionInput = new EditText(this);
        descriptionInput.setHint("Describe the incident or resource need");
        descriptionInput.setMinLines(3);
        root.addView(descriptionInput);

        Button saveButton = new Button(this);
        saveButton.setText("Save report offline");
        root.addView(saveButton);
        saveButton.setOnClickListener(view -> saveReport());

        TextView listHeading = new TextView(this);
        listHeading.setText("Saved reports");
        listHeading.setTextSize(20);
        root.addView(listHeading);

        reportList = new LinearLayout(this);
        reportList.setOrientation(LinearLayout.VERTICAL);
        root.addView(reportList);

        setContentView(scroll);
        refreshReports();
    }

    private Spinner spinner(String[] values) {
        Spinner spinner = new Spinner(this);
        ArrayAdapter<String> adapter = new ArrayAdapter<>(
            this, android.R.layout.simple_spinner_item, values
        );
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spinner.setAdapter(adapter);
        return spinner;
    }

    private void saveReport() {
        String description = descriptionInput.getText().toString().trim();
        String location = locationInput.getText().toString().trim();
        if (description.isEmpty() || location.isEmpty()) {
            descriptionInput.setError("Description is required");
            locationInput.setError("Location is required");
            return;
        }

        IncidentReport report = new IncidentReport(
            categorySpinner.getSelectedItem().toString(),
            description,
            location,
            prioritySpinner.getSelectedItem().toString()
        );

        databaseExecutor.execute(() -> {
            database.incidentReportDao().insert(report);
            runOnUiThread(() -> {
                descriptionInput.setText("");
                locationInput.setText("");
                refreshReports();
            });
        });
    }

    private void refreshReports() {
        databaseExecutor.execute(() -> {
            List<IncidentReport> reports = database.incidentReportDao().getAll();
            runOnUiThread(() -> {
                reportList.removeAllViews();
                for (IncidentReport report : reports) {
                    TextView item = new TextView(this);
                    item.setPadding(0, 16, 0, 16);
                    item.setText(
                        report.category + " • " + report.priority + "\n" +
                        report.location + "\n" + report.description + "\n" +
                        DateFormat.getDateTimeInstance().format(new Date(report.createdAt)) +
                        " • " + report.syncState
                    );
                    reportList.addView(item, new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT,
                        ViewGroup.LayoutParams.WRAP_CONTENT
                    ));
                }
            });
        });
    }

    @Override
    protected void onDestroy() {
        databaseExecutor.shutdown();
        super.onDestroy();
    }
}
