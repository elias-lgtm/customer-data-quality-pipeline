package com.eliasabdu.fieldresponse;

import android.content.Context;

import androidx.room.Database;
import androidx.room.Room;
import androidx.room.RoomDatabase;

@Database(entities = {IncidentReport.class}, version = 1, exportSchema = false)
public abstract class ResponseDatabase extends RoomDatabase {
    public abstract IncidentReportDao incidentReportDao();

    private static volatile ResponseDatabase INSTANCE;

    public static ResponseDatabase getInstance(Context context) {
        if (INSTANCE == null) {
            synchronized (ResponseDatabase.class) {
                if (INSTANCE == null) {
                    INSTANCE = Room.databaseBuilder(
                        context.getApplicationContext(),
                        ResponseDatabase.class,
                        "field-response.db"
                    ).build();
                }
            }
        }
        return INSTANCE;
    }
}
