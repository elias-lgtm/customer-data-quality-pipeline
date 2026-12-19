package com.eliasabdu.fieldresponse;

import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.Query;

import java.util.List;

@Dao
public interface IncidentReportDao {
    @Insert
    long insert(IncidentReport report);

    @Query("SELECT * FROM incident_reports ORDER BY createdAt DESC")
    List<IncidentReport> getAll();

    @Query("SELECT COUNT(*) FROM incident_reports WHERE priority = :priority")
    int countByPriority(String priority);
}
