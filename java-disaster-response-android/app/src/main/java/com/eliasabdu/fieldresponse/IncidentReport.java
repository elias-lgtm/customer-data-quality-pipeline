package com.eliasabdu.fieldresponse;

import androidx.room.Entity;
import androidx.room.PrimaryKey;

@Entity(tableName = "incident_reports")
public class IncidentReport {
    @PrimaryKey(autoGenerate = true)
    public long id;

    public String category;
    public String description;
    public String location;
    public String priority;
    public long createdAt;
    public String syncState;

    public IncidentReport(String category, String description, String location, String priority) {
        this.category = category;
        this.description = description;
        this.location = location;
        this.priority = priority;
        this.createdAt = System.currentTimeMillis();
        this.syncState = "LOCAL_ONLY";
    }
}
